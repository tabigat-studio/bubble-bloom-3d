using System;
using UnityEditor;
using UnityEngine;

/// Меню Tools > Bubble Bloom: сжатие текстур набора в PVRTC (PVR) только для iOS.
/// PVRTC в Unity объявлен устаревшим (deprecated); рекомендуемая замена - ASTC.
public static class BubbleBloomPVR
{
    const string Folder = "Assets/BubbleBloom3D_Assets/Textures";

    [MenuItem("Tools/Bubble Bloom/PVR for iOS - enable")]
    static void Enable()
    {
        // Enum.TryParse: если будущая версия Unity удалит PVRTC, проект всё равно скомпилируется.
        if (!Enum.TryParse("PVRTC_RGB4", out TextureImporterFormat rgb) ||
            !Enum.TryParse("PVRTC_RGBA4", out TextureImporterFormat rgba))
        {
            Debug.LogError("Эта версия Unity не поддерживает PVRTC. Используйте ASTC.");
            return;
        }
        foreach (var importer in Textures())
        {
            bool alpha = importer.assetPath.EndsWith("MetallicSmoothness.png");
            var settings = importer.GetPlatformTextureSettings("iPhone");
            settings.overridden = true;
            settings.format = alpha ? rgba : rgb;
            settings.maxTextureSize = 1024;
            settings.compressionQuality = 100;
            importer.SetPlatformTextureSettings(settings);
            importer.SaveAndReimport();
        }
        Debug.Log("Bubble Bloom: PVRTC включён для iOS.");
    }

    [MenuItem("Tools/Bubble Bloom/PVR for iOS - disable")]
    static void Disable()
    {
        foreach (var importer in Textures())
        {
            importer.ClearPlatformTextureSettings("iPhone");
            importer.SaveAndReimport();
        }
        Debug.Log("Bubble Bloom: настройки iOS сброшены.");
    }

    static System.Collections.Generic.IEnumerable<TextureImporter> Textures()
    {
        foreach (var guid in AssetDatabase.FindAssets("t:Texture2D", new[] { Folder }))
            if (AssetImporter.GetAtPath(AssetDatabase.GUIDToAssetPath(guid)) is TextureImporter importer)
                yield return importer;
    }
}
