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

internal static class SolidWorksHost
{
    private const double MetresPerMillimetre = 0.001;
    private const double CubicMillimetresPerCubicMetre = 1e9;
    private const int SolidBody = (int)swBodyType_e.swSolidBody;
    private const double TopologyToleranceMetres = 1e-8;
    private const string BaseExtrusion = "MDS Profile Extrusion";

    public sealed class Design
    {
        public Part[] parts { get; set; }
        public Occurrence[] occurrences { get; set; }
    }

    public sealed class Part
    {
        public string id { get; set; }
        public Profile profile { get; set; }
        public Hole[] holes { get; set; }
        public double height { get; set; }
        public AxialSection[] axial_features { get; set; }
        public EdgeFinish edge_finish { get; set; }
    }

    public sealed class EdgeFinish
    {
        public string kind { get; set; }
        public double size { get; set; }
        public string end { get; set; }
    }

    public sealed class AxialSection
    {
        public string id { get; set; }
        public Profile profile { get; set; }
        public Hole[] holes { get; set; }
        public double height { get; set; }
    }

    public sealed class Profile
    {
        public string kind { get; set; }
        public double width { get; set; }
        public double depth { get; set; }
        public double diameter { get; set; }
        public double[][] vertices { get; set; }
    }

    public sealed class Hole
    {
        public double[] center { get; set; }
        public double diameter { get; set; }
        public double? end_diameter { get; set; }
    }

    public sealed class Occurrence
    {
        public string id { get; set; }
        public string part { get; set; }
        public double[] translation { get; set; }
        public double rotation_deg { get; set; }
    }

    [STAThread]
    private static int Main(string[] args)
    {
        Console.OutputEncoding = new UTF8Encoding(false);
        try
        {
            if (args.Length < 5 || args.Length > 7)
                throw new ArgumentException("Expected MDS, report, part template, assembly template, and output directory.");
            var serializer = new JavaScriptSerializer { MaxJsonLength = Int32.MaxValue };
            var design = serializer.Deserialize<Design>(File.ReadAllText(args[0], Encoding.UTF8));
            using (var gate = new Mutex(false, @"Local\CadEngineeringAgentSolidWorks"))
            {
                bool entered;
                try { entered = gate.WaitOne(0); }
                catch (AbandonedMutexException) { entered = true; }
                if (!entered)
                    throw new InvalidOperationException("Another CAD Engineering Agent job is using the SolidWorks session.");
                try
                {
                    var measurements = args.Length <= 6 ? Build(design, args[4], args[2], args[3], args.Length == 6)
                        : ReviseHeight(design, args[4], args[5], args[6]);
                    File.WriteAllText(args[1], serializer.Serialize(measurements), new UTF8Encoding(false));
                }
                finally { gate.ReleaseMutex(); }
            }
            return 0;
        }
        catch (Exception error)
        {
            Console.Error.WriteLine(error.ToString());
            return 1;
        }
    }

    private static object Build(Design design, string directory, string partTemplate, string assemblyTemplate, bool surface)
    {
        var application = Connect();
        var previous = application.ActiveDoc as IModelDoc2;
        string previousTitle = previous == null ? null : previous.GetTitle();
        var occurrences = design.occurrences ?? new Occurrence[0];
        var partPathById = new Dictionary<string, string>(StringComparer.Ordinal);
        var parts = new Dictionary<string, object>(StringComparer.Ordinal);
        var placements = new Dictionary<string, object>(StringComparer.Ordinal);
        var artifacts = new List<string>();
        string fileToken = Guid.NewGuid().ToString("N").Substring(0, 12);
        try
        {
            partTemplate = Template(application, partTemplate, swUserPreferenceStringValue_e.swDefaultTemplatePart,
                                    ".prtdot", "--part-template");
            if (occurrences.Length > 0)
                assemblyTemplate = Template(application, assemblyTemplate,
                    swUserPreferenceStringValue_e.swDefaultTemplateAssembly, ".asmdot", "--assembly-template");

            foreach (Part part in design.parts)
            {
                // A job token avoids title collisions with CAD files open from other attempts.
                string filename = String.Format("part-{0:D3}-{1}.SLDPRT", parts.Count + 1, fileToken);
                string path = Path.Combine(directory, filename);
                CreatePart(application, part, partTemplate, path);
                parts.Add(part.id, MeasurePart(application, part.id, path, part.axial_features,
                    surface ? Path.Combine(directory, "mesh.stl") : null, part.edge_finish != null));
                partPathById.Add(part.id, path);
                artifacts.Add(filename);
            }
            if (occurrences.Length > 0)
            {
                string filename = "assembly-" + fileToken + ".SLDASM";
                string path = Path.Combine(directory, filename);
                CreateAssembly(application, assemblyTemplate, path, occurrences, partPathById);
                placements = MeasureAssembly(application, path, occurrences, partPathById);
                artifacts.Add(filename);
            }
            return new { host_version = application.RevisionNumber(), artifacts = artifacts, parts = parts,
                         occurrences = placements, measurement_version = "0.2", readback = "reopened_native" };
        }
        finally
        {
            // SOLIDWORKS can open referenced parts while resolving an assembly.
            foreach (string path in partPathById.Values)
            {
                var openedPart = application.GetOpenDocumentByName(path) as IModelDoc2;
                if (openedPart != null)
                    application.CloseDoc(openedPart.GetTitle());
            }
            var active = application.ActiveDoc as IModelDoc2;
            if (previousTitle != null && (active == null || active.GetTitle() != previousTitle))
            {
                int errors = 0;
                application.ActivateDoc3(previousTitle, false, (int)swRebuildOnActivation_e.swDontRebuildActiveDoc,
                                         ref errors);
            }
        }
    }

    private static ISldWorks Connect()
    {
        const string progId = "SldWorks.Application";
        try { return (ISldWorks)Marshal.GetActiveObject(progId); }
        catch (COMException error)
        {
            const int NoRunningObject = unchecked((int)0x800401E3);
            if (error.ErrorCode != NoRunningObject)
                throw;
            return (ISldWorks)Activator.CreateInstance(Type.GetTypeFromProgID(progId, true));
        }
    }

    private static string Template(ISldWorks application, string explicitPath,
                                   swUserPreferenceStringValue_e setting, string suffix, string flag)
    {
        string path = String.IsNullOrWhiteSpace(explicitPath)
            ? application.GetUserPreferenceStringValue((int)setting) : explicitPath;
        if (!File.Exists(path) || !String.Equals(Path.GetExtension(path), suffix, StringComparison.OrdinalIgnoreCase))
            throw new FileNotFoundException("No default " + suffix + " template found. Supply " + flag + ".", path);
        return path;
    }

    private static void CreatePart(ISldWorks application, Part part, string template, string path)
    {
        var model = application.NewDocument(template, 0, 0, 0) as IModelDoc2;
        if (model == null)
            throw new InvalidOperationException("Could not create part " + part.id);
        try
        {
            var existing = ((IPartDoc)model).GetBodies2(SolidBody, false) as Array;
            if (existing != null && existing.Length != 0)
                throw new InvalidOperationException("The part template must have no existing solids.");

            if (part.edge_finish != null)
                RevolveFinish(application, model, part);
            else if (part.axial_features == null)
                ExtrudeSection(model, part.profile, part.holes, 0, part.height, BaseExtrusion);
            else
            {
                double level = 0;
                foreach (var section in part.axial_features)
                {
                    ExtrudeSection(model, section.profile, section.holes.Where(h => !h.end_diameter.HasValue).ToArray(),
                                  level, section.height, "MDS Section " + section.id);
                    int holeIndex = 0;
                    foreach (var hole in section.holes.Where(h => h.end_diameter.HasValue))
                        CutTaper(application, model, hole, level, section.height, "MDS Taper " + section.id + " " + (++holeIndex));
                    level += section.height;
                }
            }
            Save(model, path);
        }
        finally { application.CloseDoc(model.GetTitle()); }
    }

    private static IFeature XZPlane(IModelDoc2 model)
    {
        for (var feature = model.FirstFeature() as IFeature; feature != null; feature = feature.GetNextFeature() as IFeature)
        {
            if (feature.GetTypeName2() != "RefPlane")
                continue;
            var plane = feature.GetSpecificFeature2() as IRefPlane;
            var matrix = plane == null ? null : plane.Transform.ArrayData as double[];
            if (matrix != null && matrix.Length >= 12 && Near(Math.Abs(matrix[7]), 1, 1e-9) &&
                Near(matrix[9], 0, 1e-9) && Near(matrix[10], 0, 1e-9) && Near(matrix[11], 0, 1e-9))
                return feature;
        }
        throw new InvalidOperationException("The part template has no global XZ plane.");
    }

    private static void RevolveFinish(ISldWorks application, IModelDoc2 model, Part part)
    {
        model.ClearSelection2(true);
        if (!XZPlane(model).Select2(false, 0))
            throw new InvalidOperationException("Could not select XZ for the radial profile.");
        ISketchManager sketch = model.SketchManager;
        sketch.InsertSketch(true);
        var active = sketch.ActiveSketch;
        if (active == null)
            throw new InvalidOperationException("SolidWorks did not open the radial sketch.");
        var transform = active.ModelToSketchTransform;
        var math = application.GetMathUtility() as IMathUtility;
        var finish = part.edge_finish;
        double radius = part.profile.diameter/2, h = part.height, size = finish.size;
        double shoulder = h-size, inset = radius-size;
        Func<double, double, double[]> point = (r,z) => {
            if (finish.end == "lower")
                z = h-z;
            var position = math.CreatePoint(new[]{r*MetresPerMillimetre, 0, z*MetresPerMillimetre}) as IMathPoint;
            return ((IMathPoint)position.MultiplyTransform(transform)).ArrayData as double[];
        };
        Action<double,double,double,double> line = (r1,z1,r2,z2) => {
            var a = point(r1,z1);
            var b = point(r2,z2);
            if (sketch.CreateLine(a[0],a[1],0,b[0],b[1],0) == null)
                throw new InvalidOperationException("SolidWorks did not create a radial profile segment.");
        };
        ISketchSegment axis;
        sketch.AddToDB = true;
        try
        {
            line(0,0,radius,0);
            line(radius,0,radius,shoulder);
            line(inset,h,0,h);
            line(0,h,0,0);
            if (finish.kind == "fillet")
            {
                double diagonal = size/Math.Sqrt(2);
                var a = point(radius,shoulder);
                var b = point(inset,h);
                var m = point(inset+diagonal,shoulder+diagonal);
                if (sketch.Create3PointArc(a[0],a[1],0,b[0],b[1],0,m[0],m[1],0) == null)
                    throw new InvalidOperationException("SolidWorks did not create the radial fillet arc.");
            }
            else
                line(radius,shoulder,inset,h);
            var start = point(0,-1);
            var end = point(0,h+1);
            axis = sketch.CreateCenterLine(start[0],start[1],0,end[0],end[1],0);
        }
        finally { sketch.AddToDB = false; }
        sketch.InsertSketch(true);
        var profile = model.FeatureByPositionReverse(0) as IFeature;
        var selection = model.SelectionManager as ISelectionMgr;
        var data = selection.CreateSelectData();
        data.Mark = 4;
        model.ClearSelection2(true);
        if (profile == null || !profile.Select2(false, 0) || axis == null || !axis.Select4(true, data))
            throw new InvalidOperationException("SolidWorks could not select the radial profile and axis.");
        var feature = model.FeatureManager.FeatureRevolve2(true,true,false,false,false,false,0,0,
            Math.PI*2,0,false,false,0,0,0,0,0,true,false,true);
        if (feature == null)
            throw new InvalidOperationException("SolidWorks native revolve failed.");
        feature.Name = "MDS End Revolve";
    }

    private static void WithXYSketch(IModelDoc2 model, Action<ISketchManager> draw)
    {
        model.ClearSelection2(true);
        if (!XYPlane(model).Select2(false, 0))
            throw new InvalidOperationException("Could not select the part template's XY plane.");
        ISketchManager sketch = model.SketchManager;
        sketch.InsertSketch(true);
        if (sketch.ActiveSketch == null || !IsIdentity(sketch.ActiveSketch.ModelToSketchTransform))
            throw new InvalidOperationException("The part template must provide a sketch in the global XY frame.");
        sketch.AddToDB = true;
        try { draw(sketch); }
        finally { sketch.AddToDB = false; }
    }

    private static int StartCondition(double offset)
    {
        return (int)(offset == 0 ? swStartConditions_e.swStartSketchPlane : swStartConditions_e.swStartOffset);
    }

    private static void ExtrudeSection(IModelDoc2 model, Profile profile, Hole[] holes,
                                       double offset, double height, string label)
    {
        WithXYSketch(model, sketch => {
            DrawProfile(sketch, profile);
            foreach (Hole hole in holes ?? new Hole[0])
                DrawCircle(sketch, hole.center[0], hole.center[1], hole.diameter);
        });
        int blind = (int)swEndConditions_e.swEndCondBlind;
        var extrusion = model.FeatureManager.FeatureExtrusion3(
            true, false, false, blind, blind, height * MetresPerMillimetre, 0,
            false, false, false, false, 0, 0, false, false, false, false,
            true, false, true, StartCondition(offset), offset * MetresPerMillimetre, false);
        if (extrusion == null)
            throw new InvalidOperationException("Closed profile extrusion failed: " + label);
        extrusion.Name = label;
    }

    private static void CutTaper(ISldWorks application, IModelDoc2 model, Hole hole, double offset, double height,
                                 string label)
    {
        double top = (offset+height)*MetresPerMillimetre;
        var bodies = ((IPartDoc)model).GetBodies2(SolidBody, false) as Array;
        var body = bodies == null || bodies.Length != 1 ? null : bodies.GetValue(0) as IBody2;
        var faces = body == null ? null : body.GetFaces() as Array;
        var cap = faces == null ? null : faces.Cast<IFace2>().FirstOrDefault(face => IsCap(face, top, TopologyToleranceMetres));
        model.ClearSelection2(true);
        if (cap == null || !((IEntity)cap).Select4(false, null))
            throw new InvalidOperationException("No native entry plane for tapered cut: " + label);
        var sketch = model.SketchManager;
        sketch.InsertSketch(true);
        var active = sketch.ActiveSketch;
        if (active == null)
            throw new InvalidOperationException("Could not sketch the tapered cut on its entry face.");
        var math = application.GetMathUtility() as IMathUtility;
        var world = math.CreatePoint(new[]{hole.center[0]*MetresPerMillimetre,
                                           hole.center[1]*MetresPerMillimetre, top}) as IMathPoint;
        var position = ((IMathPoint)world.MultiplyTransform(active.ModelToSketchTransform)).ArrayData as double[];
        sketch.AddToDB = true;
        try
        {
            if (sketch.CreateCircleByRadius(position[0], position[1], 0,
                                            hole.end_diameter.Value*MetresPerMillimetre/2) == null)
                throw new InvalidOperationException("Could not create the tapered entry circle.");
        }
        finally { sketch.AddToDB = false; }
        int blind = (int)swEndConditions_e.swEndCondBlind;
        double delta = hole.diameter - hole.end_diameter.Value;
        double angle = Math.Atan(Math.Abs(delta) / (2*height));
        var cut = model.FeatureManager.FeatureCut4(true, false, false, blind, blind, height*MetresPerMillimetre, 0,
            true, false, delta > 0, false, angle, 0, false, false, false, false,
            false, false, true, false, true, false, StartCondition(0), 0, false, false);
        if (cut == null)
            throw new InvalidOperationException("Tapered cut failed: " + label);
        cut.Name = label;
    }

    private static IDimension HeightDimension(IModelDoc2 model, string name = BaseExtrusion)
    {
        var dimension = model.Parameter("D1@" + name) as IDimension;
        if (dimension == null)
            throw new InvalidOperationException("The original MDS extrusion driving dimension is missing.");
        return dimension;
    }

    private static double HeightMm(IDimension dimension)
    {
        var values = dimension.GetSystemValue3((int)swInConfigurationOpts_e.swThisConfiguration, null) as double[];
        if (values == null || values.Length != 1)
            throw new InvalidOperationException("Expected one native extrusion depth.");
        return values[0] / MetresPerMillimetre;
    }

    private static object ReviseHeight(Design design, string directory, string source, string hash)
    {
        if (design.parts.Length != 1 || design.occurrences.Length != 0)
            throw new InvalidOperationException("A native revision requires a standalone part.");
        var application = Connect();
        var part = design.parts[0];
        var beforeGeometry = MeasurePart(application, part.id, source);
        string name = "revised-" + Guid.NewGuid().ToString("N").Substring(0, 12) + ".SLDPRT";
        string path = Path.Combine(directory, name);
        int errors = 0, warnings = 0;
        var copy = application.OpenDoc6(source, (int)swDocumentTypes_e.swDocPART,
            (int)swOpenDocOptions_e.swOpenDocOptions_Silent, "", ref errors, ref warnings) as IModelDoc2;
        if (copy == null)
            throw new IOException("SolidWorks could not open the copied native part for editing.");
        double before;
        try
        {
            if (errors != 0)
                throw new IOException("SolidWorks native edit open errors " + errors);
            var dimension = HeightDimension(copy);
            before = HeightMm(dimension);
            int code = dimension.SetSystemValue3(part.height * MetresPerMillimetre,
                (int)swSetValueInConfiguration_e.swSetValue_InThisConfiguration, null);
            if (code != (int)swSetValueReturnStatus_e.swSetValue_Successful || !copy.EditRebuild3())
                throw new InvalidOperationException("Updating the existing SolidWorks extrusion failed: " + code);
            Save(copy, path);
        }
        finally { application.CloseDoc(copy.GetTitle()); }
        var afterGeometry = MeasurePart(application, part.id, path);
        var reopened = Reopen(application, path, swDocumentTypes_e.swDocPART);
        double after;
        try { after = HeightMm(HeightDimension(reopened)); }
        finally { application.CloseDoc(reopened.GetTitle()); }
        return new {
            host_version = application.RevisionNumber(), artifacts = new[] {name},
            parts = new Dictionary<string, object> {{part.id, afterGeometry}},
            occurrences = new Dictionary<string, object>(), measurement_version = "0.2", readback = "reopened_native",
            parameter_update = new { source_sha256 = hash, feature = BaseExtrusion, before_height_mm = before,
                after_height_mm = after, before_geometry = beforeGeometry, after_geometry = afterGeometry }
        };
    }

    private static IFeature XYPlane(IModelDoc2 model)
    {
        for (var feature = model.FirstFeature() as IFeature; feature != null; feature = feature.GetNextFeature() as IFeature)
        {
            if (feature.GetTypeName2() != "RefPlane")
                continue;
            var plane = feature.GetSpecificFeature2() as IRefPlane;
            if (plane != null && IsIdentity(plane.Transform))
                return feature;
        }
        throw new InvalidOperationException("No reference plane with the standard global XY frame in the part template.");
    }

    private static bool IsIdentity(IMathTransform transform)
    {
        var data = transform == null ? null : transform.ArrayData as double[];
        double[] identity = { 1, 0, 0, 0, 1, 0, 0, 0, 1, 0, 0, 0, 1 };
        return data != null && data.Length >= identity.Length &&
            identity.Select((expected, index) => Near(expected, data[index], 1e-9)).All(value => value);
    }

    private static bool Near(double a, double b, double tolerance)
    {
        return Math.Abs(a - b) <= tolerance;
    }

    private static void DrawProfile(ISketchManager sketch, Profile profile)
    {
        switch (profile.kind)
        {
            case "circle":
                DrawCircle(sketch, 0, 0, profile.diameter);
                break;
            case "rectangle":
                double x = profile.width * MetresPerMillimetre / 2;
                double y = profile.depth * MetresPerMillimetre / 2;
                var segments = sketch.CreateCornerRectangle(-x, -y, 0, x, y, 0) as Array;
                if (segments == null || segments.Length != 4)
                    throw new InvalidOperationException("SolidWorks did not create a four-segment rectangle.");
                break;
            case "polygon":
                for (int i = 0; i < profile.vertices.Length; ++i)
                {
                    var a = profile.vertices[i];
                    var b = profile.vertices[(i+1) % profile.vertices.Length];
                    if (sketch.CreateLine(a[0]*MetresPerMillimetre, a[1]*MetresPerMillimetre, 0,
                                          b[0]*MetresPerMillimetre, b[1]*MetresPerMillimetre, 0) == null)
                        throw new InvalidOperationException("SolidWorks did not create a polygon edge.");
                }
                break;
            default:
                throw new InvalidDataException("Unsupported part profile: " + profile.kind);
        }
    }

    private static void DrawCircle(ISketchManager sketch, double x, double y, double diameter)
    {
        if (sketch.CreateCircleByRadius(x * MetresPerMillimetre, y * MetresPerMillimetre, 0,
                                      diameter * MetresPerMillimetre / 2) == null)
            throw new InvalidOperationException("SolidWorks did not create a sketch circle.");
    }

    private static object MeasurePart(ISldWorks application, string id, string path, AxialSection[] sections = null,
                                      string meshPath = null, bool radial = false)
    {
        var model = Reopen(application, path, swDocumentTypes_e.swDocPART);
        try
        {
            var bodies = ((IPartDoc)model).GetBodies2(SolidBody, false) as Array;
            int solidCount = bodies == null ? 0 : bodies.Length;
            if (solidCount != 1)
                throw new InvalidOperationException("Expected one saved solid for " + id + ", measured " + solidCount + ".");
            var body = (IBody2)bodies.GetValue(0);
            var boundsMetres = new double[6];
            for (int axis = 0; axis < 3; axis++)
            {
                boundsMetres[axis] = Extremum(body, axis, -1);
                boundsMetres[axis + 3] = Extremum(body, axis, 1);
            }
            var properties = body.GetMassProperties(1.0) as double[];
            if (properties == null || properties.Length < 4 || !(properties[3] > 0) || Double.IsInfinity(properties[3]))
                throw new InvalidOperationException("No positive saved solid volume for part " + id);
            var measured = new Dictionary<string, object> {
                {"bounds_mm", boundsMetres.Select(value => value / MetresPerMillimetre).ToArray()},
                {"volume_mm3", properties[3] * CubicMillimetresPerCubicMetre},
                {"centroid_mm", properties.Take(3).Select(value => value / MetresPerMillimetre).ToArray()},
                {"solid_count", solidCount},
                {"holes", sections == null && !radial ? MeasureHoles(body, boundsMetres[2], boundsMetres[5], id) : new List<object>()}
            };
            if (radial)
            {
                var revolve = model.FeatureByPositionReverse(0) as IFeature;
                if (revolve == null || revolve.Name != "MDS End Revolve" ||
                    !(revolve.GetDefinition() is IRevolveFeatureData2))
                    throw new InvalidDataException("No saved native SolidWorks revolve.");
                measured.Add("features", new[] {new {name = revolve.Name, kind = "revolve"}});
            }
            if (sections != null)
            {
                var depths = new Dictionary<string, double>();
                foreach (var section in sections)
                {
                    string label = "MDS Section " + section.id;
                    depths.Add(label, SectionDepth(model, label));
                    int holeIndex = 0;
                    foreach (var hole in section.holes.Where(h => h.end_diameter.HasValue))
                    {
                        label = "MDS Taper " + section.id + " " + (++holeIndex);
                        depths.Add(label, SectionDepth(model, label));
                    }
                }
                measured.Add("section_depths_mm", depths);
            }
            if (meshPath != null)
                SaveSurface(application, model, meshPath);
            return measured;
        }
        finally { application.CloseDoc(model.GetTitle()); }
    }

    private static double SectionDepth(IModelDoc2 model, string label)
    {
        for (var feature = model.FirstFeature() as IFeature; feature != null; feature = feature.GetNextFeature() as IFeature)
            if (feature.Name == label)
            {
                var data = feature.GetDefinition() as IExtrudeFeatureData2;
                if (data != null)
                    return data.GetDepth(true) / MetresPerMillimetre;
            }
        throw new InvalidDataException("No native extrusion depth for " + label);
    }

    private static void SaveSurface(ISldWorks application, IModelDoc2 model, string path)
    {
        int units = (int)swUserPreferenceIntegerValue_e.swExportStlUnits;
        int quality = (int)swUserPreferenceIntegerValue_e.swSTLQuality;
        int origin = (int)swUserPreferenceToggle_e.swSTLDontTranslateToPositive;
        int binary = (int)swUserPreferenceToggle_e.swSTLBinaryFormat;
        int oldUnits = application.GetUserPreferenceIntegerValue(units);
        int oldQuality = application.GetUserPreferenceIntegerValue(quality);
        bool oldOrigin = application.GetUserPreferenceToggle(origin);
        bool oldBinary = application.GetUserPreferenceToggle(binary);
        try
        {
            application.SetUserPreferenceIntegerValue(units, (int)swLengthUnit_e.swMM);
            application.SetUserPreferenceIntegerValue(quality, (int)swSTLQuality_e.swSTLQuality_Fine);
            application.SetUserPreferenceToggle(origin, true);
            application.SetUserPreferenceToggle(binary, true);
            Save(model, path);
        }
        finally
        {
            application.SetUserPreferenceIntegerValue(units, oldUnits);
            application.SetUserPreferenceIntegerValue(quality, oldQuality);
            application.SetUserPreferenceToggle(origin, oldOrigin);
            application.SetUserPreferenceToggle(binary, oldBinary);
        }
    }

    private static List<object> MeasureHoles(IBody2 body, double lowerZ, double upperZ, string id)
    {
        var faces = body.GetFaces() as Array;
        if (faces == null || !(upperZ > lowerZ))
            throw new InvalidOperationException("Saved part has no measurable faces or thickness: " + id);
        double endTolerance = Math.Min(TopologyToleranceMetres, (upperZ - lowerZ) / 4);
        var lowerCap = faces.Cast<IFace2>().SingleOrDefault(face => IsCap(face, lowerZ, endTolerance));
        var upperCap = faces.Cast<IFace2>().SingleOrDefault(face => IsCap(face, upperZ, endTolerance));
        if (lowerCap == null || upperCap == null)
            throw new InvalidOperationException("Could not find both native planar end faces on part " + id);

        var loops = lowerCap.GetLoops() as Array;
        if (loops == null)
            throw new InvalidOperationException("Could not read native end-face loops on part " + id);
        var holes = new List<object>();
        foreach (ILoop2 loop in loops.Cast<ILoop2>().Where(candidate => !candidate.IsOuter()))
        {
            var edgeArray = loop.GetEdges() as Array;
            var edges = edgeArray == null ? new IEdge[0] : edgeArray.Cast<IEdge>().ToArray();
            var circle = edges.Length == 0 ? null : CircularEdge(edges[0]);
            if (circle == null || !edges.All(edge =>
                SameCircle(circle, CircularEdge(edge)) && AdjacentFaces(edge).Any(face =>
                    IsThroughCylinder(face, circle, upperZ, endTolerance))))
                throw new InvalidOperationException("Native end-face loop is not a measured axial through hole on part " + id);
            holes.Add(new {
                center_mm = new double[] { circle[0] / MetresPerMillimetre, circle[1] / MetresPerMillimetre },
                diameter_mm = 2 * circle[6] / MetresPerMillimetre,
            });
        }
        var upperLoops = upperCap.GetLoops() as Array;
        if (upperLoops == null || upperLoops.Cast<ILoop2>().Count(loop => !loop.IsOuter()) != holes.Count)
            throw new InvalidOperationException("Native end-face hole counts differ on part " + id);
        return holes;
    }

    private static IEnumerable<IFace2> AdjacentFaces(IEdge edge)
    {
        var faces = edge.GetTwoAdjacentFaces2() as Array;
        return faces == null ? Enumerable.Empty<IFace2>() : faces.Cast<IFace2>().Where(face => face != null);
    }

    private static bool IsCap(IFace2 face, double z, double tolerance)
    {
        var surface = face.GetSurface() as ISurface;
        var plane = surface != null && surface.IsPlane() ? surface.PlaneParams as double[] : null;
        return plane != null && plane.Length == 6 && Axial(plane, 0) && Near(plane[5], z, tolerance);
    }

    private static bool IsThroughCylinder(IFace2 face, double[] circle, double upperZ, double tolerance)
    {
        var surface = face.GetSurface() as ISurface;
        var cylinder = surface != null && surface.IsCylinder() ? surface.CylinderParams as double[] : null;
        var edges = face.GetEdges() as Array;
        return SameCircle(circle, cylinder) && edges != null && edges.Cast<IEdge>().Any(edge =>
        {
            var boundary = CircularEdge(edge);
            return SameCircle(circle, boundary) && Near(boundary[2], upperZ, tolerance) &&
                AdjacentFaces(edge).Any(neighbour => IsCap(neighbour, upperZ, tolerance));
        });
    }

    private static double[] CircularEdge(IEdge edge)
    {
        var curve = edge.GetCurve() as ICurve;
        return curve != null && curve.IsCircle() ? curve.CircleParams as double[] : null;
    }

    private static bool SameCircle(double[] expected, double[] observed)
    {
        return expected.Length == 7 && Axial(expected, 3) && expected[6] > 0 &&
            observed != null && observed.Length == 7 && Axial(observed, 3) && observed[6] > 0 &&
            Near(expected[0], observed[0], TopologyToleranceMetres) &&
            Near(expected[1], observed[1], TopologyToleranceMetres) &&
            Near(expected[6], observed[6], TopologyToleranceMetres);
    }

    private static bool Axial(double[] axis, int offset)
    {
        return Near(axis[offset], 0, 1e-9) && Near(axis[offset + 1], 0, 1e-9) &&
            Near(Math.Abs(axis[offset + 2]), 1, 1e-9);
    }

    private static double Extremum(IBody2 body, int axis, int sign)
    {
        double x = 0, y = 0, z = 0;
        if (!body.GetExtremePoint(axis == 0 ? sign : 0, axis == 1 ? sign : 0, axis == 2 ? sign : 0,
                                  out x, out y, out z))
            throw new InvalidOperationException("SolidWorks could not query the solid's extreme point.");
        return new double[] { x, y, z }[axis];
    }

    private static void CreateAssembly(ISldWorks application, string template, string path,
                                       Occurrence[] occurrences, Dictionary<string, string> partPaths)
    {
        var model = application.NewDocument(template, 0, 0, 0) as IModelDoc2;
        if (model == null)
            throw new InvalidOperationException("Could not create the assembly.");
        try
        {
            var assembly = (IAssemblyDoc)model;
            if (assembly.GetComponentCount(true) != 0)
                throw new InvalidOperationException("The assembly template must have no components.");

            string[] paths = occurrences.Select(occurrence => partPaths[occurrence.part]).ToArray();
            string[] coordinateSystems = paths.Select(_ => "").ToArray();
            double[] transforms = occurrences.SelectMany(Transform).ToArray();
            var inserted = assembly.AddComponents3(paths, transforms, coordinateSystems) as Array;
            if (inserted == null || inserted.Length != paths.Length)
                throw new InvalidOperationException("SolidWorks did not insert every component.");
            for (int index = 0; index < inserted.Length; index++)
            {
                var component = (IComponent2)inserted.GetValue(index);
                if (!String.Equals(component.GetPathName(), paths[index], StringComparison.OrdinalIgnoreCase))
                    throw new InvalidOperationException("SolidWorks returned an unexpected component path for " + occurrences[index].id);
                component.ComponentReference = occurrences[index].id;
            }
            model.EditRebuild3();
            Save(model, path);
        }
        finally { application.CloseDoc(model.GetTitle()); }
    }

    private static double[] Transform(Occurrence occurrence)
    {
        double radians = (occurrence.rotation_deg % 360) * Math.PI / 180;
        double c = Math.Cos(radians), s = Math.Sin(radians);
        var translated = occurrence.translation.Select(value => value * MetresPerMillimetre).ToArray();
        // SOLIDWORKS stores the images of X, Y and Z, then translation and scale.
        return new double[] { c, s, 0, -s, c, 0, 0, 0, 1, translated[0], translated[1], translated[2], 1, 0, 0, 0 };
    }

    private static Dictionary<string, object> MeasureAssembly(ISldWorks application, string path,
            Occurrence[] occurrences, Dictionary<string, string> partPaths)
    {
        var model = Reopen(application, path, swDocumentTypes_e.swDocASSEMBLY);
        try
        {
            var assembly = (IAssemblyDoc)model;
            var components = assembly.GetComponents(true) as Array;
            if (components == null || components.Length != occurrences.Length)
                throw new InvalidOperationException("Saved assembly component count differs from the MDS.");

            var partsByPath = partPaths.ToDictionary(pair => pair.Value, pair => pair.Key, StringComparer.OrdinalIgnoreCase);
            var expectedById = occurrences.ToDictionary(occurrence => occurrence.id, StringComparer.Ordinal);
            var readback = new Dictionary<string, object>(StringComparer.Ordinal);
            foreach (IComponent2 component in components)
            {
                string id = component.ComponentReference;
                string part;
                if (String.IsNullOrEmpty(id) || !expectedById.ContainsKey(id) ||
                    !partsByPath.TryGetValue(component.GetPathName(), out part) || component.GetModelDoc2() == null)
                    throw new InvalidOperationException("Saved component ID or resolved part link is unavailable: " + id);
                if (part != expectedById[id].part)
                    throw new InvalidOperationException("Saved component references the wrong part: " + id);

                var native = component.Transform2;
                var matrix = native == null ? null : native.ArrayData as double[];
                if (matrix == null || matrix.Length != 16)
                    throw new InvalidOperationException("Saved component has no usable transform: " + id);
                var expected = Transform(expectedById[id]);
                for (int index = 0; index < 9; index++)
                {
                    if (!Near(expected[index], matrix[index], 1e-6))
                        throw new InvalidOperationException("Saved component orientation differs from the MDS: " + id);
                }
                if (!Near(1, matrix[12], 1e-9))
                    throw new InvalidOperationException("Saved component has a non-unit scale: " + id);

                readback.Add(id, new {
                    part = part,
                    translation_mm = matrix.Skip(9).Take(3).Select(value => value / MetresPerMillimetre).ToArray(),
                    rotation_deg = Math.Atan2(matrix[1], matrix[0]) * 180 / Math.PI,
                });
            }
            return readback;
        }
        finally { application.CloseDoc(model.GetTitle()); }
    }

    private static IModelDoc2 Reopen(ISldWorks application, string path, swDocumentTypes_e type)
    {
        if (application.GetOpenDocumentByName(path) != null)
            throw new InvalidOperationException("The saved document is still open before readback: " + path);
        int errors = 0, warnings = 0;
        var options = swOpenDocOptions_e.swOpenDocOptions_ReadOnly | swOpenDocOptions_e.swOpenDocOptions_Silent;
        if (type == swDocumentTypes_e.swDocASSEMBLY)
            options |= swOpenDocOptions_e.swOpenDocOptions_OverrideDefaultLoadLightweight;
        var model = application.OpenDoc6(path, (int)type, (int)options, "", ref errors, ref warnings) as IModelDoc2;
        if (model == null || errors != 0)
        {
            if (model != null)
                application.CloseDoc(model.GetTitle());
            throw new IOException("SolidWorks could not read back " + path + "; codes " + errors + "/" + warnings);
        }
        return model;
    }

    private static void Save(IModelDoc2 model, string path)
    {
        if (File.Exists(path))
            throw new IOException("Refusing to replace a CAD file: " + path);
        model.ClearSelection2(true);
        int errors = 0, warnings = 0;
        if (!model.Extension.SaveAs3(path, (int)swSaveAsVersion_e.swSaveAsCurrentVersion,
                (int)swSaveAsOptions_e.swSaveAsOptions_Silent, null, null, ref errors, ref warnings) ||
            errors != 0 || !File.Exists(path) || new FileInfo(path).Length == 0)
            throw new IOException("SolidWorks did not save " + path + "; codes " + errors + "/" + warnings);
    }
}
