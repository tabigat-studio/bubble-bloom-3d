using System.Globalization;
using System.IO;
using UnityEditor;
using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

/// Меню Tools > Bubble Bloom > Setup: материалы PBR, свечение, bloom и кинематографичная цветокоррекция.
public static class BubbleBloomSetup
{
    const string Root = "Assets/BubbleBloom3D_Assets";

    [MenuItem("Tools/Bubble Bloom/Setup")]
    static void Run()
    {
        var lit = Shader.Find("Universal Render Pipeline/Lit");
        if (!lit) { Debug.LogError("Нужен проект на URP."); return; }
        CreateMaterials(lit);
        RemapModels();
        CreatePostProcessing();
        AssetDatabase.SaveAssets();
        Debug.Log("Bubble Bloom: настройка завершена.");
    }

    static Texture2D Load(string name, bool normal, bool linear)
    {
        string path = $"{Root}/Textures/{name}.png";
        var importer = (TextureImporter)AssetImporter.GetAtPath(path);
        if (importer == null) return null;
        importer.textureType = normal ? TextureImporterType.NormalMap : TextureImporterType.Default;
        importer.sRGBTexture = !linear;
        importer.alphaSource = TextureImporterAlphaSource.FromInput;
        importer.maxTextureSize = 1024;
        importer.SaveAndReimport();
        return AssetDatabase.LoadAssetAtPath<Texture2D>(path);
    }

    static void CreateMaterials(Shader lit)
    {
        var lines = File.ReadAllLines($"{Root}/Materials/Materials.csv");
        for (int i = 1; i < lines.Length; i++)
        {
            var c = lines[i].Split(',');
            string path = $"{Root}/Materials/{c[0]}.mat";
            var m = AssetDatabase.LoadAssetAtPath<Material>(path);
            if (!m) { m = new Material(lit); AssetDatabase.CreateAsset(m, path); }

            if (c[0] == "Water_Blue")
            {
                m.shader = Shader.Find("BubbleBloom/PlanarWater");
                EditorUtility.SetDirty(m);
                continue;
            }

            ColorUtility.TryParseHtmlString("#" + c[1], out var color);
            float smoothness = float.Parse(c[2], CultureInfo.InvariantCulture);
            float emission = float.Parse(c[4], CultureInfo.InvariantCulture);
            m.SetColor("_BaseColor", color);
            m.SetFloat("_Metallic", 0f);
            m.SetFloat("_Smoothness", smoothness);

            if (c[3].Length > 0)
            {
                m.SetTexture("_BaseMap", Load(c[3] + "_BaseColor", false, false));
                m.SetTexture("_BumpMap", Load(c[3] + "_Normal", true, true));
                m.SetFloat("_BumpScale", c[3] == "Gloss" ? 0.15f : 0.8f);
                m.EnableKeyword("_NORMALMAP");
                m.SetTexture("_MetallicGlossMap", Load(c[3] + "_MetallicSmoothness", false, true));
                m.EnableKeyword("_METALLICSPECGLOSSMAP");
                m.SetFloat("_Smoothness", 1f); // блеск берётся из карты
            }
            if (emission > 0f)
            {
                m.EnableKeyword("_EMISSION");
                m.SetColor("_EmissionColor", color.linear * (1f + emission * 3f));
                m.globalIlluminationFlags = MaterialGlobalIlluminationFlags.BakedEmissive;
            }
            EditorUtility.SetDirty(m);
        }
    }

    static void RemapModels()
    {
        foreach (var guid in AssetDatabase.FindAssets("t:Model", new[] { Root }))
        {
            string path = AssetDatabase.GUIDToAssetPath(guid);
            var importer = AssetImporter.GetAtPath(path) as ModelImporter;
            if (importer == null) continue;
            foreach (var line in File.ReadAllLines($"{Root}/Materials/Materials.csv"))
            {
                string name = line.Split(',')[0];
                var m = AssetDatabase.LoadAssetAtPath<Material>($"{Root}/Materials/{name}.mat");
                if (m) importer.AddRemap(new AssetImporter.SourceAssetIdentifier(typeof(Material), name), m);
            }
            importer.SaveAndReimport();
        }
    }

    static void CreatePostProcessing()
    {
        string path = $"{Root}/Materials/BubbleBloom_Cinematic.asset";
        var profile = AssetDatabase.LoadAssetAtPath<VolumeProfile>(path);
        if (!profile)
        {
            profile = ScriptableObject.CreateInstance<VolumeProfile>();
            AssetDatabase.CreateAsset(profile, path);

            var bloom = Add<Bloom>(profile);
            bloom.threshold.Override(1.0f); bloom.intensity.Override(0.6f); bloom.scatter.Override(0.65f);
            var tone = Add<Tonemapping>(profile);
            tone.mode.Override(TonemappingMode.Neutral); // сохраняет яркие цвета шариков
            var grade = Add<ColorAdjustments>(profile);
            grade.contrast.Override(10f); grade.saturation.Override(8f);
            var vignette = Add<Vignette>(profile);
            vignette.intensity.Override(0.22f); vignette.smoothness.Override(0.45f);
        }

        var volume = Object.FindAnyObjectByType<Volume>();
        if (!volume || volume.name != "BubbleBloom_Volume")
        {
            var existing = GameObject.Find("BubbleBloom_Volume");
            volume = existing ? existing.GetComponent<Volume>() : new GameObject("BubbleBloom_Volume").AddComponent<Volume>();
        }
        volume.isGlobal = true;
        volume.priority = 10;
        volume.sharedProfile = profile;

        var cam = Camera.main;
        if (cam)
        {
            cam.allowHDR = true;
            cam.GetUniversalAdditionalCameraData().renderPostProcessing = true;
            EditorUtility.SetDirty(cam);
        }
        UnityEditor.SceneManagement.EditorSceneManager.MarkAllScenesDirty();
    }

    static T Add<T>(VolumeProfile profile) where T : VolumeComponent
    {
        var component = profile.Add<T>();
        component.name = typeof(T).Name;
        AssetDatabase.AddObjectToAsset(component, profile);
        return component;
    }
}
