using System;
using System.Collections.Generic;
using System.IO;
using System.Linq;
using System.Runtime.InteropServices;
using System.Text;
using System.Threading;
using System.Web.Script.Serialization;
using SolidWorks.Interop.sldworks;
using SolidWorks.Interop.swconst;

internal static class SolidWorksM2Entrypoint
{
    [STAThread]
    private static int Main(string[] args)
    {
        Console.OutputEncoding = new UTF8Encoding(false);
        try
        {
            if (args.Length != 4)
                throw new ArgumentException("Expected job, worker report, part template and assembly template.");
            var serializer = new JavaScriptSerializer();
            var job = serializer.Deserialize<SolidWorksHost.M2Job>(File.ReadAllText(args[0]));
            using (var gate = new Mutex(false, @"Local\CadEngineeringAgentSolidWorks"))
            {
                bool entered;
                try { entered = gate.WaitOne(0); }
                catch (AbandonedMutexException) { entered = true; }
                if (!entered)
                    throw new InvalidOperationException("host_busy: another CAD Engineering Agent job is active.");
                try
                {
                    object result = SolidWorksHost.BuildM2(job, Path.GetDirectoryName(args[0]), args[2], args[3]);
                    using (var output = new StreamWriter(new FileStream(args[1], FileMode.CreateNew), new UTF8Encoding(false)))
                        output.WriteLine(serializer.Serialize(result));
                }
                finally { gate.ReleaseMutex(); }
            }
            return 0;
        }
        catch (Exception error)
        {
            Console.Error.WriteLine(error);
            return 1;
        }
    }
}

internal static partial class SolidWorksHost
{
    public sealed class M2Job
    {
        public string mesh_file { get; set; }
        public M2Box solid { get; set; }
        public M2Box surface { get; set; }
    }

    public sealed class M2Box
    {
        public double width_mm { get; set; }
        public double depth_mm { get; set; }
        public double height_mm { get; set; }
        public double[] origin_mm { get; set; }
    }

    public static object BuildM2(M2Job job, string directory, string partTemplate, string assemblyTemplate)
    {
        ISldWorks application = Connect();
        if (!application.Visible && application.GetDocumentCount() == 0)
            application.Visible = true;
        if (!application.Visible)
            throw new InvalidOperationException("host_not_ready: an interactive SOLIDWORKS session is needed.");
        partTemplate = Template(application, partTemplate, swUserPreferenceStringValue_e.swDefaultTemplatePart,
                                ".prtdot", "--part-template");
        assemblyTemplate = Template(application, assemblyTemplate, swUserPreferenceStringValue_e.swDefaultTemplateAssembly,
                                    ".asmdot", "--assembly-template");
        string token = Guid.NewGuid().ToString("N").Substring(0, 10);
        string solidPath = Path.Combine(directory, "solid-" + token + ".SLDPRT");
        string meshPath = Path.Combine(directory, "mesh-" + token + ".SLDPRT");
        string graphicsPath = Path.Combine(directory, "graphics-" + token + ".SLDPRT");
        string patchPath = Path.Combine(directory, "surface-" + token + ".SLDPRT");
        string assemblyPath = Path.Combine(directory, "hybrid-" + token + ".SLDASM");
        string stepPath = Path.Combine(directory, "solid-" + token + ".step");
        var checks = new Dictionary<string, object>();
        var artifacts = new List<string>();
        var parts = new Dictionary<string, string>();
        var occurrences = new List<Occurrence>();

        var solid = new Part { id = "solid", height = job.solid.height_mm, holes = new Hole[0],
            profile = new Profile { kind = "rectangle", width = job.solid.width_mm, depth = job.solid.depth_mm } };
        CreatePart(application, solid, partTemplate, solidPath);
        artifacts.Add(Path.GetFileName(solidPath));
        var native = Reopen(application, solidPath, swDocumentTypes_e.swDocPART);
        try
        {
            var bodies = Bodies((IPartDoc)native, swBodyType_e.swSolidBody).Where(b => !b.IsMeshBody() && !b.IsGraphicsBody()).ToArray();
            var extrusion = ((IPartDoc)native).FeatureByName(BaseExtrusion) as IFeature;
            double[] spans = bodies.Length == 1
                ? Enumerable.Range(0, 3).Select(i => (Extremum(bodies[0], i, 1) - Extremum(bodies[0], i, -1)) / MetresPerMillimetre).ToArray()
                : new double[0];
            bool valid = spans.Length == 3 && extrusion != null &&
                Near(spans[0], job.solid.width_mm, 1e-4) && Near(spans[1], job.solid.depth_mm, 1e-4) &&
                Near(spans[2], job.solid.height_mm, 1e-4);
            checks.Add("native_solid", new { status = valid ? "pass" : "fail", detail = "Reopened named native extrusion and body extents.",
                extent_mm = spans, solid_count = bodies.Length, feature = extrusion == null ? null : extrusion.Name });
            try
            {
                Save(native, stepPath);
                string prefix;
                using (var stream = new StreamReader(stepPath))
                    prefix = stream.ReadLine();
                if (prefix == null || prefix.Trim() != "ISO-10303-21;")
                    throw new IOException("No STEP Part 21 header.");
                artifacts.Add(Path.GetFileName(stepPath));
                checks.Add("step_export", new { status = "pass", detail = "STEP Part 21 exported from the reopened native solid; mesh and display excluded." });
            }
            catch (Exception error) { checks.Add("step_export", Failed(error)); }
        }
        finally { application.CloseDoc(native.GetTitle()); }
        parts.Add("solid", solidPath);
        occurrences.Add(Placed("solid", new [] {job.solid.origin_mm[0] + job.solid.width_mm / 2,
            job.solid.origin_mm[1] + job.solid.depth_mm / 2, job.solid.origin_mm[2]}));

        string meshSource = Path.Combine(directory, job.mesh_file);
        bool meshVerified = false;
        try
        {
            ImportM2Mesh(application, meshSource, meshPath, false, token);
            artifacts.Add(Path.GetFileName(meshPath));
            var imported = Reopen(application, meshPath, swDocumentTypes_e.swDocPART);
            try
            {
                var bodies = CandidateBodies(imported).Where(b => b.IsMeshBody() && !b.IsGraphicsBody()).ToArray();
                var analyticMeshes = bodies.Select(b => (IMeshBody)b.GetMeshBody()).ToArray();
                int facets = analyticMeshes.Sum(b => b.GetFacetCount());
                meshVerified = bodies.Length > 0 && facets > 0;
                string sampleName = meshVerified ? WriteMeshSamples(analyticMeshes, directory, token) : null;
                if (sampleName != null)
                    artifacts.Add(sampleName);
                checks.Add("mesh_body", new { status = meshVerified ? "pass" : "fail",
                    detail = "Reopened analytical Mesh BREP classified by IBody2.IsMeshBody.", mesh_bodies = bodies.Length,
                    facets = facets, sample_artifact = sampleName });
            }
            finally { application.CloseDoc(imported.GetTitle()); }
            if (meshVerified)
            {
                parts.Add("mesh", meshPath);
                occurrences.Add(Placed("mesh", new double[3]));
            }
        }
        catch (Exception error) { checks["mesh_body"] = Failed(error); }

        try
        {
            ImportM2Mesh(application, meshSource, graphicsPath, true, token);
            artifacts.Add(Path.GetFileName(graphicsPath));
            var graphic = Reopen(application, graphicsPath, swDocumentTypes_e.swDocPART);
            try
            {
                var bodies = CandidateBodies(graphic).Where(b => b.IsGraphicsBody()).ToArray();
                int facets = bodies.Sum(b => ((IGraphicsBody)b.GetGraphicsBody()).GetFacetCount());
                bool separate = Bodies((IPartDoc)graphic, swBodyType_e.swSolidBody).Length == 0 &&
                                Bodies((IPartDoc)graphic, swBodyType_e.swSheetBody).Length == 0;
                if (facets > 0 && separate)
                {
                    parts.Add("graphics", graphicsPath);
                    occurrences.Add(Placed("graphics", new double[3]));
                }
                checks.Add("graphics_body", new { status = facets > 0 && separate ? "pass" : "not_verified",
                    detail = "Reopened display import; graphics facets and absence of engineering bodies checked independently.",
                    display_only = separate, facets = facets });
            }
            finally { application.CloseDoc(graphic.GetTitle()); }
        }
        catch (Exception error) { checks["graphics_body"] = Failed(error); }

        try
        {
            CreateM2Surface(application, partTemplate, patchPath, job.surface);
            artifacts.Add(Path.GetFileName(patchPath));
            var sheet = Reopen(application, patchPath, swDocumentTypes_e.swDocPART);
            try
            {
                var surfaces = Bodies((IPartDoc)sheet, swBodyType_e.swSheetBody).Where(b => !b.IsMeshBody() && !b.IsGraphicsBody()).ToArray();
                bool openSheet = surfaces.Length == 1 && Bodies((IPartDoc)sheet, swBodyType_e.swSolidBody).Length == 0;
                var faces = openSheet ? surfaces[0].GetFaces() as Array : null;
                var face = faces != null && faces.Length == 1 ? faces.GetValue(0) as IFace2 : null;
                double area = face == null ? 0 : face.GetArea() * 1e6;
                bool matched = face != null && ((ISurface)face.GetSurface()).IsPlane() &&
                               Near(area, job.surface.width_mm * job.surface.depth_mm, 1e-3);
                checks.Add("native_surface", new { status = openSheet ? "pass" : "fail", detail = "Reopened open native sheet with zero solids.",
                    surface_bodies = surfaces.Length });
                checks.Add("surface_patch", new { status = matched ? "pass" : "fail",
                    detail = "Reopened planar native sheet measured against the requested rectangular patch area.", area_mm2 = area });
                if (openSheet)
                {
                    parts.Add("surface", patchPath);
                    occurrences.Add(Placed("surface", job.surface.origin_mm));
                }
            }
            finally { application.CloseDoc(sheet.GetTitle()); }
        }
        catch (Exception error)
        {
            checks["native_surface"] = Failed(error);
            checks["surface_patch"] = Failed(error);
        }

        if (meshVerified)
        {
            try
            {
                var instances = occurrences.ToArray();
                CreateAssembly(application, assemblyTemplate, assemblyPath, instances, parts);
                artifacts.Add(Path.GetFileName(assemblyPath));
                var measured = MeasureAssembly(application, assemblyPath, instances, parts);
                checks.Add("hybrid_assembly", new { status = "pass",
                    detail = "Reopened resolved assembly references to parametric solid and analytic mesh; optional surface and graphics references verified when included.",
                    occurrences = measured });
            }
            catch (Exception error) { checks["hybrid_assembly"] = Failed(error); }
            finally
            {
                foreach (string path in parts.Values)
                {
                    var loaded = application.GetOpenDocumentByName(path) as IModelDoc2;
                    if (loaded != null)
                        application.CloseDoc(loaded.GetTitle());
                }
            }
        }
        else
        {
            checks.Add("hybrid_assembly", new { status = "not_verified", detail = "No reopened analytic mesh reference." });
        }
        return new { host_version = application.RevisionNumber(), artifacts = artifacts, checks = checks,
                     readback = "reopened_native" };
    }

    private static object Failed(Exception error)
    {
        return new { status = "fail", detail = error.Message };
    }

    private static string WriteMeshSamples(IMeshBody[] bodies, string directory, string token)
    {
        var points = new List<double[]>();
        foreach (IMeshBody body in bodies)
        {
            var facets = body.GetFacets() as Array;
            if (facets == null)
                continue;
            int stride = Math.Max(1, (facets.Length + 255) / 256);
            for (int index = 0; index < facets.Length; index += stride)
            {
                var facet = facets.GetValue(index) as IFacet;
                var vertices = facet == null ? null : facet.GetFacetVertices() as Array;
                if (vertices == null || vertices.Length != 3)
                    continue;
                foreach (var vertex in vertices.OfType<IVertex>())
                {
                    var point = vertex.GetPoint() as double[];
                    if (point != null && point.Length == 3)
                        points.Add(point.Select(n => n / MetresPerMillimetre).ToArray());
                }
            }
        }
        if (points.Count == 0)
            return null;
        string name = "mesh-samples-" + token + ".json";
        using (var report = new StreamWriter(new FileStream(Path.Combine(directory, name), FileMode.CreateNew), new UTF8Encoding(false)))
            report.WriteLine(new JavaScriptSerializer().Serialize(new { sample_points_mm = points }));
        return name;
    }

    private static Occurrence Placed(string name, double[] translation)
    {
        return new Occurrence { id = name, part = name, translation = translation, rotation_deg = 0 };
    }

    private static IBody2[] Bodies(IPartDoc part, swBodyType_e type)
    {
        var bodies = part.GetBodies2((int)type, false) as Array;
        return bodies == null ? new IBody2[0] : bodies.OfType<IBody2>().ToArray();
    }

    private static IEnumerable<IBody2> CandidateBodies(IModelDoc2 model)
    {
        var part = (IPartDoc)model;
        var bodies = Bodies(part, swBodyType_e.swAllBodies);
        if (bodies.Length != 0)
            return bodies;
        // Graphics imports may expose their body only through the feature tree selection.
        var located = new List<IBody2>();
        var selection = (ISelectionMgr)model.SelectionManager;
        for (var feature = model.FirstFeature() as IFeature; feature != null; feature = feature.GetNextFeature() as IFeature)
        {
            var folder = feature.GetSpecificFeature2() as IBodyFolder;
            var grouped = folder == null ? null : folder.GetBodies() as Array;
            if (grouped != null)
                located.AddRange(grouped.OfType<IBody2>());
            if (model.Extension.SelectByID2(feature.Name, "GRAPHICSBODY", 0, 0, 0, false, 0, null, 0))
            {
                var body = selection.GetSelectedObject6(1, -1) as IBody2;
                if (body != null)
                    located.Add(body);
            }
        }
        model.ClearSelection2(true);
        return located.Distinct();
    }

    private static void ImportM2Mesh(ISldWorks app, string source, string destination, bool graphics, string token)
    {
        int type = (int)swUserPreferenceIntegerValue_e.swImportStlVrmlModelType;
        int units = (int)swUserPreferenceIntegerValue_e.swImportStlVrmlUnits;
        int mesh = (int)swUserPreferenceToggle_e.swVrmlStlImportAsPSMesh;
        int segmented = (int)swUserPreferenceToggle_e.swVrmlStlImportSegmented;
        int oldType = app.GetUserPreferenceIntegerValue(type), oldUnit = app.GetUserPreferenceIntegerValue(units);
        bool oldMesh = app.GetUserPreferenceToggle(mesh), oldSegmented = app.GetUserPreferenceToggle(segmented);
        var mode = graphics ? swImportStlVrmlModelType_e.swImportStlVrmlModelType_Graphics
                            : swImportStlVrmlModelType_e.swImportStlVrmlModelType_Surface;
        // A unique source name avoids associating a user's currently open STL with this attempt.
        string scratch = Path.Combine(Path.GetDirectoryName(destination), (graphics ? "display-" : "scan-") + token + ".stl");
        File.Copy(source, scratch, false);
        IModelDoc2 imported = null;
        try
        {
            app.SetUserPreferenceToggle(mesh, !graphics);
            app.SetUserPreferenceToggle(segmented, false);
            if (!app.SetUserPreferenceIntegerValue(type, (int)mode) ||
                !app.SetUserPreferenceIntegerValue(units, (int)swLengthUnit_e.swMM) ||
                app.GetUserPreferenceToggle(mesh) != !graphics || app.GetUserPreferenceToggle(segmented))
                throw new InvalidOperationException("Could not set scoped mesh import preferences.");
            int errors = 0;
            imported = app.LoadFile4(scratch, "", null, ref errors) as IModelDoc2;
            if (imported == null || errors != 0)
                throw new IOException("SOLIDWORKS could not import the STL, error " + errors);
            Save(imported, destination);
        }
        finally
        {
            if (imported != null)
                app.CloseDoc(imported.GetTitle());
            app.SetUserPreferenceIntegerValue(type, oldType);
            app.SetUserPreferenceIntegerValue(units, oldUnit);
            app.SetUserPreferenceToggle(mesh, oldMesh);
            app.SetUserPreferenceToggle(segmented, oldSegmented);
        }
    }

    private static void CreateM2Surface(ISldWorks app, string template, string path, M2Box patch)
    {
        var model = app.NewDocument(template, 0, 0, 0) as IModelDoc2;
        if (model == null)
            throw new IOException("Could not create native sheet part.");
        try
        {
            double width = patch.width_mm * MetresPerMillimetre;
            double depth = patch.depth_mm * MetresPerMillimetre;
            WithXYSketch(model, sketch => {
                sketch.CreateLine(0, 0, 0, width, 0, 0);
                sketch.CreateLine(width, 0, 0, width, depth, 0);
                sketch.CreateLine(width, depth, 0, 0, depth, 0);
                sketch.CreateLine(0, depth, 0, 0, 0, 0);
            });
            model.SketchManager.InsertSketch(true);
            var feature = model.FeatureByPositionReverse(0) as IFeature;
            model.ClearSelection2(true);
            if (feature == null || !feature.Select2(false, 1) || !model.InsertPlanarRefSurface())
                throw new InvalidOperationException("SolidWorks did not make the planar surface feature.");
            model.EditRebuild3();
            Save(model, path);
        }
        finally { app.CloseDoc(model.GetTitle()); }
    }
}
