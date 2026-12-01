using System.Collections.Generic;
using UnityEngine;

namespace Horizonte.Presentation
{
    /// <summary>Turns the rotors of a wind farm (the prefab's "rotor_…" pieces) round their hubs.</summary>
    public sealed class Spinner : MonoBehaviour
    {
        readonly List<Transform> rotors = new List<Transform>();

        void Start()
        {
            foreach (Transform child in transform)
                if (child.name.StartsWith("rotor_")) rotors.Add(child);
            // Each starts at its own angle.
            for (int k = 0; k < rotors.Count; k++) rotors[k].Rotate(0, 0, k * 47 + transform.position.x * 13, Space.Self);
        }

        void Update()
        {
            float dt = Time.deltaTime;
            // Blades face -Z: they turn about the model's Z axis, the bigger ones a little slower.
            for (int k = 0; k < rotors.Count; k++) rotors[k].Rotate(0, 0, (k == 0 ? -55 : -68) * dt, Space.Self);
        }
    }

    /// <summary>Smoke from chimneys or steam from vents: soft puffs that rise, spread and fade, always facing the camera.</summary>
    public sealed class Plume : MonoBehaviour
    {
        /// <summary>Openings in the building's own space, and the look of the puffs.</summary>
        public Vector3[] Mouths;
        public Color Colour = new Color(.8f, .8f, .8f);
        public float Size = 2.4f, Rise = 2.2f, Life = 7f, Opacity = .5f;
        /// <summary>Width of each opening: wide ones (cooling towers) breathe out over their whole mouth, with more puffs.</summary>
        public float Radius;
        public int PerMouth = 7;
        static Material look;
        static Mesh quad;
        readonly List<(Transform t, Renderer r, Vector3 mouth, float age)> puffs = new List<(Transform, Renderer, Vector3, float)>();
        MaterialPropertyBlock block;

        void Start()
        {
            block = new MaterialPropertyBlock();
            foreach (var mouth in Mouths)
                for (int k = 0; k < PerMouth; k++)
                {
                    var go = new GameObject("Bocanada", typeof(MeshFilter), typeof(MeshRenderer));
                    go.transform.SetParent(transform, false);
                    go.GetComponent<MeshFilter>().sharedMesh = Quad();
                    var r = go.GetComponent<MeshRenderer>();
                    r.sharedMaterial = Look();
                    r.shadowCastingMode = UnityEngine.Rendering.ShadowCastingMode.Off;
                    r.receiveShadows = false;
                    // Spread over the opening on a sunflower spiral, so neighbouring puffs never start in the same place.
                    float a = k * 2.39996f, d = Radius * Mathf.Sqrt((k + .5f) / PerMouth);
                    var start = mouth + new Vector3(Mathf.Cos(a) * d, 0, Mathf.Sin(a) * d);
                    puffs.Add((go.transform, r, start, Life * ((k * 5) % PerMouth) / PerMouth + mouth.x * .37f));
                }
        }

        void Update()
        {
            var cam = Camera.main;
            if (cam == null) return;
            float dt = Time.deltaTime, scale = Mathf.Max(.01f, transform.lossyScale.x);
            // A light breeze from the west.
            var wind = new Vector3(.55f, 0, .2f);
            for (int k = 0; k < puffs.Count; k++)
            {
                var (t, r, mouth, age) = puffs[k];
                age = (age + dt) % Life;
                puffs[k] = (t, r, mouth, age);
                float f = age / Life;
                t.position = transform.TransformPoint(mouth) + (Vector3.up * Rise + wind) * age * scale;
                t.rotation = cam.transform.rotation;
                t.localScale = Vector3.one * Size * (.55f + 1.9f * f);
                var c = Colour;
                c.a = Opacity * Mathf.Clamp01(f * 8) * (1 - f);
                block.SetColor("_BaseColor", c);
                r.SetPropertyBlock(block);
            }
        }

        static Mesh Quad()
        {
            if (quad != null) return quad;
            quad = new Mesh { name = "Bocanada" };
            quad.SetVertices(new[] { new Vector3(-.5f, -.5f, 0), new Vector3(.5f, -.5f, 0), new Vector3(.5f, .5f, 0), new Vector3(-.5f, .5f, 0) });
            quad.SetUVs(0, new[] { new Vector2(0, 0), new Vector2(1, 0), new Vector2(1, 1), new Vector2(0, 1) });
            quad.SetTriangles(new[] { 0, 3, 2, 0, 2, 1 }, 0);
            quad.RecalculateNormals();
            quad.RecalculateBounds();
            return quad;
        }

        /// <summary>A soft round blot, see-through toward its edge.</summary>
        internal static Texture2D Blot()
        {
            Look();
            return (Texture2D)look.GetTexture("_BaseMap");
        }

        static Material Look()
        {
            if (look != null) return look;
            const int n = 64;
            var tex = new Texture2D(n, n, TextureFormat.RGBA32, false) { wrapMode = TextureWrapMode.Clamp, name = "Bocanada" };
            var pixels = new Color32[n * n];
            for (int y = 0; y < n; y++)
            for (int x = 0; x < n; x++)
            {
                float dx = (x + .5f) / n * 2 - 1, dy = (y + .5f) / n * 2 - 1;
                float a = Mathf.Clamp01(1 - Mathf.Sqrt(dx * dx + dy * dy));
                pixels[y * n + x] = new Color32(255, 255, 255, (byte)(a * a * (3 - 2 * a) * 255));
            }
            tex.SetPixels32(pixels);
            tex.Apply();
            look = new Material(Palette.Get("Selection")) { name = "Humo" };
            look.SetTexture("_BaseMap", tex);
            look.SetColor("_BaseColor", Color.white);
            look.renderQueue = 3050;
            return look;
        }
    }

    /// <summary>
    /// The light street lamps throw on the ground: a warm pool under each one, added on top of the street and only lit at
    /// night. Far cheaper than real lights, of which a city has hundreds.
    /// </summary>
    public static class LampLight
    {
        const float Radius = 6.5f;
        static Material pool;

        /// <summary>Additive, so overlapping pools brighten each other; DayNight sets its strength with the hour.</summary>
        public static Material Pool
        {
            get
            {
                if (pool != null) return pool;
                pool = new Material(Palette.Get("Selection")) { name = "Luz de faroles" };
                pool.SetTexture("_BaseMap", Plume.Blot());
                pool.SetFloat("_Blend", 2);
                pool.SetFloat("_SrcBlend", (float)UnityEngine.Rendering.BlendMode.SrcAlpha);
                pool.SetFloat("_DstBlend", (float)UnityEngine.Rendering.BlendMode.One);
                pool.SetFloat("_ZWrite", 0);
                pool.renderQueue = 2990;
                pool.SetColor("_BaseColor", new Color(1, .8f, .5f, 0));
                return pool;
            }
        }

        /// <summary>Sets how bright the pools are: 0 by day, 1 at full night.</summary>
        public static void SetStrength(float s)
        {
            Strength = s;
            Pool.SetColor("_BaseColor", new Color(1, .78f, .48f, .55f * s));
        }

        /// <summary>Current strength; by day the pools are not drawn at all.</summary>
        public static float Strength { get; private set; }

        public static Mesh Build(List<Vector3> centres, Mesh mesh)
        {
            if (mesh == null) mesh = new Mesh { name = "Luz de faroles" };
            mesh.Clear();
            if (centres.Count == 0) return mesh;
            var v = new List<Vector3>(centres.Count * 4);
            var uv = new List<Vector2>(centres.Count * 4);
            var tris = new List<int>(centres.Count * 6);
            foreach (var c in centres)
            {
                int n = v.Count;
                float y = c.y + .1f;
                v.Add(new Vector3(c.x - Radius, y, c.z - Radius)); uv.Add(new Vector2(0, 0));
                v.Add(new Vector3(c.x - Radius, y, c.z + Radius)); uv.Add(new Vector2(0, 1));
                v.Add(new Vector3(c.x + Radius, y, c.z + Radius)); uv.Add(new Vector2(1, 1));
                v.Add(new Vector3(c.x + Radius, y, c.z - Radius)); uv.Add(new Vector2(1, 0));
                tris.Add(n); tris.Add(n + 1); tris.Add(n + 2);
                tris.Add(n); tris.Add(n + 2); tris.Add(n + 3);
            }
            mesh.indexFormat = v.Count > 65000 ? UnityEngine.Rendering.IndexFormat.UInt32 : UnityEngine.Rendering.IndexFormat.UInt16;
            mesh.SetVertices(v);
            mesh.SetUVs(0, uv);
            mesh.SetTriangles(tris, 0);
            mesh.RecalculateNormals();
            mesh.RecalculateBounds();
            return mesh;
        }
    }
}
