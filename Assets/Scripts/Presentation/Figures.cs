using System.Collections.Generic;
using UnityEngine;

namespace Horizonte.Presentation
{
    /// <summary>
    /// People for the streets, the forest and the building sites: simple placeholder figures 1.7 m tall, facing +Z, or the
    /// artist's persona*.fbx models once they are in Assets/Modelos. Workers get a hard hat and vest; lumberjacks an axe.
    /// </summary>
    public static class Figures
    {
        public enum Role { Walker, Worker, Lumberjack }

        static Mesh body, hat, axe, log;
        static Material[][] looks;
        static readonly Dictionary<string, Material> colours = new Dictionary<string, Material>();

        static readonly string[] Shirts = { "#D9534F", "#F0AD4E", "#5BC0DE", "#5CB85C", "#F7F7F2", "#8E6CC8", "#E58AB0", "#2F6FAE" };
        static readonly string[] Trousers = { "#2E3A4F", "#5A4A3A", "#3B3B3B", "#6C7A89" };
        static readonly string[] Skins = { "#F1C7A5", "#C98E64", "#8D5A3B", "#E0AC82" };
        static readonly string[] Hair = { "#2B211C", "#5A3B22", "#9A6B3F", "#1C1C1C" };
        static readonly string[] Shoes = { "#2B2522", "#4A3426", "#E8E6E0", "#1E2433" };

        /// <summary>A plain coloured material that shares the shader already in the build.</summary>
        public static Material Colour(string hex, float smoothness = .2f, float metallic = 0)
        {
            string key = hex + smoothness + metallic;
            if (colours.TryGetValue(key, out var m)) return m;
            ColorUtility.TryParseHtmlString(hex, out var c);
            m = new Material(Palette.Get("StreetLamp")) { name = "Figura " + hex };
            m.SetColor("_BaseColor", c);
            m.SetFloat("_Smoothness", smoothness);
            m.SetFloat("_Metallic", metallic);
            m.enableInstancing = true;
            return colours[key] = m;
        }

        /// <summary>
        /// An artist's person (Resources/Personas), cut into five pieces that move: the body with the head, and each arm
        /// and leg hanging from its shoulder or hip. Each piece has a sub-mesh per role, in the order of <see cref="Roles"/>.
        /// </summary>
        sealed class Person
        {
            public readonly Mesh[] Parts = new Mesh[5];
            public readonly Vector3[] Pivots = new Vector3[5];
            public readonly int[][] Roles = new int[5][];
            public float Top;
        }

        static readonly string[] PartNames = { "Torso", "BrazoI", "BrazoD", "PiernaI", "PiernaD" };
        /// <summary>Trousers, shirt, skin, hair, shoes and eyes: what each material of the model is painted as.</summary>
        const int Roles = 6;
        /// <summary>Where the placeholder figure's head ends: the hats are made for it.</summary>
        const float SimpleTop = 1.645f;

        static int PartOf(string name)
        {
            string n = name.ToLowerInvariant();
            bool arm = n.StartsWith("arm") || n.StartsWith("brazo"), leg = n.StartsWith("leg") || n.StartsWith("pierna");
            if (!arm && !leg) return 0;
            bool left = n.EndsWith("l") || n.EndsWith("izq") || n.EndsWith("i") || n.Contains("left");
            return (arm ? 1 : 3) + (left ? 0 : 1);
        }

        static int RoleOf(string material)
        {
            string n = material.ToLowerInvariant();
            if (n.Contains("jean") || n.Contains("pant") || n.Contains("trouser")) return 0;
            if (n.Contains("skin") || n.Contains("piel")) return 2;
            if (n.Contains("hair") || n.Contains("pelo")) return 3;
            if (n.Contains("shoe") || n.Contains("zapat")) return 4;
            if (n.Contains("dark") || n.Contains("eye") || n.Contains("ojo")) return 5;
            return 1;
        }

        /// <summary>
        /// Cuts a model into its moving pieces, scaled to 1.7 m, standing on the ground at the origin and facing +Z.
        /// Thumbs, ground shadows and anything else that is not part of the body are left out.
        /// </summary>
        static Person Cut(GameObject model)
        {
            var root = model.transform;
            var pieces = new Transform[5];
            foreach (var t in root.GetComponentsInChildren<Transform>(true))
            {
                int g = PartOf(t.name);
                if (g > 0 && pieces[g] == null) pieces[g] = t;
            }
            var lists = new List<CombineInstance>[5, Roles];
            var all = new List<CombineInstance>();
            Vector3? face = null;
            foreach (var mf in root.GetComponentsInChildren<MeshFilter>(true))
            {
                string n = mf.name.ToLowerInvariant();
                var mr = mf.GetComponent<MeshRenderer>();
                if (mf.sharedMesh == null || mr == null || n.StartsWith("thumb") || n.Contains("pulgar") || n.Contains("shadow") || n.Contains("sombra")) continue;
                if (n.StartsWith("nose") || n.StartsWith("nariz") || n.StartsWith("eye")) face = mf.transform.position;
                int part = 0;
                for (var t = mf.transform; t != null && t != root; t = t.parent)
                    if (PartOf(t.name) > 0)
                    {
                        part = PartOf(t.name);
                        break;
                    }
                var mesh = mf.sharedMesh;
                var mats = mr.sharedMaterials;
                for (int s = 0; s < mesh.subMeshCount; s++)
                {
                    int role = RoleOf(s < mats.Length && mats[s] != null ? mats[s].name : "");
                    var ci = new CombineInstance { mesh = mesh, subMeshIndex = s, transform = mf.transform.localToWorldMatrix };
                    (lists[part, role] ??= new List<CombineInstance>()).Add(ci);
                    all.Add(ci);
                }
            }
            if (all.Count == 0) return null;
            var whole = new Mesh();
            whole.CombineMeshes(all.ToArray(), true, true);
            var b = whole.bounds;
            Object.Destroy(whole);
            if (b.size.y < 1e-4f) return null;
            // 1.7 m tall, feet on the ground, centred; turned round if the face looks toward -Z.
            float scale = 1.7f / b.size.y;
            var fit = Matrix4x4.Scale(Vector3.one * scale) * Matrix4x4.Translate(new Vector3(-b.center.x, -b.min.y, -b.center.z));
            if (face.HasValue && face.Value.z < b.center.z) fit = Matrix4x4.Rotate(Quaternion.Euler(0, 180, 0)) * fit;

            var person = new Person { Top = 1.7f };
            for (int p = 0; p < 5; p++)
            {
                var pivot = p == 0 || pieces[p] == null ? Vector3.zero : fit.MultiplyPoint3x4(pieces[p].position);
                var move = Matrix4x4.Translate(-pivot) * fit;
                var byRole = new List<CombineInstance>();
                var roles = new List<int>();
                for (int r = 0; r < Roles; r++)
                {
                    if (lists[p, r] == null) continue;
                    var items = lists[p, r].ToArray();
                    for (int k = 0; k < items.Length; k++) items[k].transform = move * items[k].transform;
                    var m = new Mesh();
                    m.CombineMeshes(items, true, true);
                    byRole.Add(new CombineInstance { mesh = m });
                    roles.Add(r);
                }
                if (byRole.Count == 0) continue;
                var piece = new Mesh { name = "Persona " + PartNames[p] };
                piece.CombineMeshes(byRole.ToArray(), false, false);
                piece.RecalculateBounds();
                foreach (var ci in byRole) Object.Destroy(ci.mesh);
                if (p == 0) person.Top = piece.bounds.max.y;
                person.Parts[p] = piece;
                person.Pivots[p] = pivot;
                person.Roles[p] = roles.ToArray();
            }
            return person.Parts[0] == null ? null : person;
        }

        static Person[] people;

        static void Load()
        {
            if (body != null) return;
            var found = new List<Person>();
            foreach (var model in Resources.LoadAll<GameObject>("Personas"))
            {
                var person = Cut(model);
                if (person != null) found.Add(person);
                else Debug.LogWarning($"Horizonte: la persona {model.name} no se pudo preparar.");
            }
            people = found.ToArray();

            var b = new MeshBuilder(4);
            // Trousers, shirt, skin, hair.
            b.Box(0, new Vector3(-.09f, 0, 0), new Vector3(.15f, .82f, .2f));
            b.Box(0, new Vector3(.09f, 0, 0), new Vector3(.15f, .82f, .2f));
            b.Box(1, new Vector3(0, .8f, 0), new Vector3(.44f, .58f, .24f));
            b.Box(1, new Vector3(-.27f, .86f, 0), new Vector3(.1f, .5f, .14f));
            b.Box(1, new Vector3(.27f, .86f, 0), new Vector3(.1f, .5f, .14f));
            b.Cylinder(2, new Vector3(0, 1.38f, 0), .12f, .25f, 8);
            b.Box(3, new Vector3(0, 1.6f, -.01f), new Vector3(.25f, .09f, .26f));
            body = b.ToMesh();

            b = new MeshBuilder(1);
            b.Cylinder(0, new Vector3(0, 1.58f, 0), .17f, .13f, 8);
            b.Box(0, new Vector3(0, 1.58f, .1f), new Vector3(.3f, .03f, .14f));
            hat = b.ToMesh();

            b = new MeshBuilder(2);
            // Handle along +Y from the hand, head at the top.
            b.Box(0, new Vector3(0, 0, 0), new Vector3(.05f, .85f, .05f));
            b.Box(1, new Vector3(.08f, .7f, 0), new Vector3(.2f, .14f, .04f));
            axe = b.ToMesh();

            b = new MeshBuilder(2);
            b.Cylinder(0, new Vector3(0, 0, 0), .14f, 1.8f, 7);
            b.Cylinder(1, new Vector3(0, 1.8f, 0), .13f, .01f, 7);
            log = b.ToMesh();

            looks = new Material[12][];
            for (int k = 0; k < looks.Length; k++)
                looks[k] = new[] { Colour(Trousers[k % 4]), Colour(Shirts[k % 8]), Colour(Skins[(k * 3) % 4]), Colour(Hair[(k * 5 + 1) % 4]) };
        }

        /// <summary>Screen height (share of the screen) above which the detailed person is drawn, and below which nobody is.</summary>
        const float DetailedFrom = .035f, CulledBelow = .008f;

        /// <summary>
        /// A person standing at the origin of a new object, facing +Z. Its child "Cuerpo" bobs when walking. Close to the
        /// camera it is the artist's model with arms and legs that swing; further away the simple figure; far away nothing.
        /// </summary>
        public static GameObject Create(Transform parent, uint seed, Role role = Role.Walker)
        {
            Load();
            var go = new GameObject(role == Role.Walker ? "Persona" : role == Role.Worker ? "Trabajador" : "Leñador");
            go.transform.SetParent(parent, false);
            var look = (Material[])looks[seed % (uint)looks.Length].Clone();
            if (role == Role.Worker) look[1] = Colour("#F28C28");
            if (role == Role.Lumberjack)
            {
                look[1] = Colour("#B23A2E");
                look[0] = Colour("#3C4A5C");
            }
            var bodyRoot = new GameObject("Cuerpo").transform;
            bodyRoot.SetParent(go.transform, false);

            var simple = new GameObject("Figura", typeof(MeshFilter), typeof(MeshRenderer));
            simple.GetComponent<MeshFilter>().sharedMesh = body;
            simple.GetComponent<MeshRenderer>().sharedMaterials = look;
            simple.transform.SetParent(bodyRoot, false);
            var far = new List<Renderer> { simple.GetComponent<MeshRenderer>() };
            var near = new List<Renderer>();

            Person person = people.Length > 0 ? people[seed % (uint)people.Length] : null;
            float lift = 0;
            if (person != null)
            {
                lift = Mathf.Max(0, person.Top - SimpleTop);
                var roleLook = new[] { look[0], look[1], look[2], look[3], Colour(Shoes[seed / 3 % (uint)Shoes.Length]), Colour("#141414", .6f) };
                var detailed = new GameObject("Persona detallada").transform;
                detailed.SetParent(bodyRoot, false);
                var gait = go.AddComponent<Gait>();
                for (int p = 0; p < 5; p++)
                {
                    if (person.Parts[p] == null) continue;
                    var piece = new GameObject(PartNames[p], typeof(MeshFilter), typeof(MeshRenderer));
                    piece.transform.SetParent(detailed, false);
                    piece.transform.localPosition = person.Pivots[p];
                    piece.GetComponent<MeshFilter>().sharedMesh = person.Parts[p];
                    var mats = new Material[person.Roles[p].Length];
                    for (int k = 0; k < mats.Length; k++) mats[k] = roleLook[person.Roles[p][k]];
                    var mr = piece.GetComponent<MeshRenderer>();
                    mr.sharedMaterials = mats;
                    near.Add(mr);
                    if (p == 0) gait.Torso = mr;
                }
                var limb = detailed.transform;
                gait.ArmL = limb.Find(PartNames[1]) ?? limb;
                gait.ArmR = limb.Find(PartNames[2]) ?? limb;
                gait.LegL = limb.Find(PartNames[3]) ?? limb;
                gait.LegR = limb.Find(PartNames[4]) ?? limb;
            }

            void Hat(string name, Material material)
            {
                far.Add(Part(bodyRoot, name, hat, material, Vector3.zero, Quaternion.identity).GetComponent<MeshRenderer>());
                if (person != null) near.Add(Part(bodyRoot, name + " (cerca)", hat, material, Vector3.up * lift, Quaternion.identity).GetComponent<MeshRenderer>());
            }

            if (role == Role.Worker) Hat("Casco", Colour("#F2C230", .5f));
            if (role == Role.Lumberjack)
            {
                Hat("Gorro", Colour("#2E5E3A"));
                var axeLook = new[] { Colour("#7A5332"), Colour("#8A9096", .5f, .7f) };
                var tool = Part(bodyRoot, "Hacha", axe, null, new Vector3(.3f, .62f, .1f), Quaternion.Euler(-20, 0, 0));
                tool.GetComponent<MeshRenderer>().sharedMaterials = axeLook;
                var gait = go.GetComponent<Gait>();
                if (gait != null)
                {
                    // Close up the axe is in the hand of the arm on his +X side, and goes up with it.
                    int side = person.Pivots[2].x > person.Pivots[1].x ? 2 : 1;
                    gait.AxeArm = side == 2 ? gait.ArmR : gait.ArmL;
                    float hand = person.Parts[side] != null ? person.Parts[side].bounds.min.y + .07f : -.6f;
                    far.Add(tool.GetComponent<MeshRenderer>());
                    var held = Part(gait.AxeArm, "Hacha (cerca)", axe, null, new Vector3(0, hand, .06f), Quaternion.Euler(-20, 0, 0));
                    held.GetComponent<MeshRenderer>().sharedMaterials = axeLook;
                    near.Add(held.GetComponent<MeshRenderer>());
                }
                var carried = Part(bodyRoot, "Tronco", log, null, new Vector3(-.05f, 1.45f, -.9f), Quaternion.Euler(80, 0, 0));
                carried.GetComponent<MeshRenderer>().sharedMaterials = new[] { Palette.Get("Trunk"), Colour("#C9A26B") };
                carried.SetActive(false);
            }
            foreach (var r in go.GetComponentsInChildren<MeshRenderer>(true))
            {
                r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                r.receiveShadows = false;
            }
            // The camera picks the figure: off screen nothing is drawn, and the distance decides which one.
            var lods = go.AddComponent<LODGroup>();
            lods.SetLODs(person != null
                ? new[] { new LOD(DetailedFrom, near.ToArray()), new LOD(CulledBelow, far.ToArray()) }
                : new[] { new LOD(CulledBelow, far.ToArray()) });
            lods.RecalculateBounds();
            return go;
        }

        /// <summary>Swings the arms and legs of a detailed person to a point of the stride; amount 0 stands still.</summary>
        public static void Stride(GameObject person, float phase, float amount = 1)
        {
            var gait = person.GetComponent<Gait>();
            if (gait != null) gait.Stride(phase, amount);
        }

        /// <summary>The log a lumberjack carries on the shoulder; shown on the way back.</summary>
        public static void Carry(GameObject person, bool carrying)
        {
            var t = person.transform.Find("Cuerpo/Tronco");
            if (t != null) t.gameObject.SetActive(carrying);
        }

        /// <summary>Raises and swings the axe while chopping (0 to 1 over a stroke).</summary>
        public static void Swing(GameObject person, float stroke)
        {
            var t = person.transform.Find("Cuerpo/Hacha");
            if (t == null) return;
            float angle = stroke < .7f ? Mathf.Lerp(-20, -150, stroke / .7f) : Mathf.Lerp(-150, -20, (stroke - .7f) / .3f);
            t.localRotation = Quaternion.Euler(angle, 0, 0);
            // The detailed lumberjack swings his whole arm, with the axe in his hand.
            var gait = person.GetComponent<Gait>();
            if (gait != null) gait.Hold(angle + 20);
        }

        static GameObject Part(Transform parent, string name, Mesh mesh, Material material, Vector3 position, Quaternion rotation)
        {
            var go = new GameObject(name, typeof(MeshFilter), typeof(MeshRenderer));
            go.transform.SetParent(parent, false);
            go.transform.localPosition = position;
            go.transform.localRotation = rotation;
            go.GetComponent<MeshFilter>().sharedMesh = mesh;
            if (material != null) go.GetComponent<MeshRenderer>().sharedMaterial = material;
            return go;
        }

        /// <summary>A light bob in step with walking, on the figure's "Cuerpo".</summary>
        public static void Bob(GameObject person, float phase)
        {
            var t = person.transform.GetChild(0);
            t.localPosition = new Vector3(0, Mathf.Abs(Mathf.Sin(phase)) * .06f, 0);
            Stride(person, phase);
        }
    }
}
