using UnityEngine;
using UnityEngine.Rendering;
using UnityEngine.Rendering.Universal;

/// Planar reflection для плоской воды (URP). Повесить на объект пруда.
[DisallowMultipleComponent]
[RequireComponent(typeof(Renderer))]
public class PlanarReflection : MonoBehaviour
{
    [Range(0.25f, 1f)] public float resolutionScale = 0.5f; // на слабых телефонах 0.35
    public LayerMask reflectLayers = ~(1 << 4);             // всё, кроме слоя Water
    public float clipOffset = 0.02f;

    static readonly int ReflectionTex = Shader.PropertyToID("_ReflectionTex");
    Camera reflectionCamera;
    RenderTexture texture;
    Renderer water;
    MaterialPropertyBlock block;

    void OnEnable()
    {
        water = GetComponent<Renderer>();
        block = new MaterialPropertyBlock();
        gameObject.layer = 4;
        var go = new GameObject("ReflectionCamera") { hideFlags = HideFlags.HideAndDontSave };
        reflectionCamera = go.AddComponent<Camera>();
        reflectionCamera.enabled = false;
        var data = reflectionCamera.GetUniversalAdditionalCameraData();
        data.renderPostProcessing = false;
        data.renderShadows = false;
    }

    void OnDisable()
    {
        if (reflectionCamera) Destroy(reflectionCamera.gameObject);
        if (texture) { texture.Release(); Destroy(texture); }
        if (water) water.SetPropertyBlock(null);
    }

    void LateUpdate()
    {
        var main = Camera.main;
        if (!main || !water.isVisible) return;

        int w = Mathf.Max(64, Mathf.RoundToInt(main.pixelWidth * resolutionScale));
        int h = Mathf.Max(64, Mathf.RoundToInt(main.pixelHeight * resolutionScale));
        if (!texture || texture.width != w || texture.height != h)
        {
            if (texture) { texture.Release(); Destroy(texture); }
            texture = new RenderTexture(w, h, 24, RenderTextureFormat.DefaultHDR);
        }

        reflectionCamera.CopyFrom(main);
        reflectionCamera.enabled = false;
        reflectionCamera.cullingMask = main.cullingMask & reflectLayers;

        Vector3 point = new Vector3(0f, water.bounds.max.y, 0f);
        Vector3 n = Vector3.up;
        float d = -Vector3.Dot(n, point);
        Matrix4x4 mirror = Matrix4x4.identity;
        mirror.m10 = -2f * n.y * n.x; mirror.m11 = 1f - 2f * n.y * n.y; mirror.m12 = -2f * n.y * n.z; mirror.m13 = -2f * d * n.y;
        Matrix4x4 view = main.worldToCameraMatrix * mirror;
        reflectionCamera.worldToCameraMatrix = view;

        Vector3 p = view.MultiplyPoint(point + n * clipOffset);
        Vector3 cn = view.MultiplyVector(n).normalized;
        var plane = new Vector4(cn.x, cn.y, cn.z, -Vector3.Dot(p, cn));
        reflectionCamera.projectionMatrix = main.projectionMatrix;
        Matrix4x4 projection = reflectionCamera.CalculateObliqueMatrix(plane);
        // Дополнительное зеркало по X сохраняет порядок вершин (не нужен GL.invertCulling).
        reflectionCamera.projectionMatrix = Matrix4x4.Scale(new Vector3(-1f, 1f, 1f)) * projection;

        var request = new UniversalRenderPipeline.SingleCameraRequest { destination = texture };
        if (RenderPipeline.SupportsRenderRequest(reflectionCamera, request))
            RenderPipeline.SubmitRenderRequest(reflectionCamera, request);

        water.GetPropertyBlock(block);
        block.SetTexture(ReflectionTex, texture);
        water.SetPropertyBlock(block);
    }
}
