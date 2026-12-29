Shader "BubbleBloom/PlanarWater"
{
    Properties
    {
        _Color ("Water color", Color) = (0.12, 0.35, 0.4, 1)
        _Strength ("Reflection strength", Range(0,1)) = 0.65
        _Ripple ("Ripple", Range(0,0.02)) = 0.004
    }
    SubShader
    {
        Tags { "RenderPipeline"="UniversalPipeline" "RenderType"="Opaque" "Queue"="Geometry" }
        Pass
        {
            Tags { "LightMode"="UniversalForward" }
            HLSLPROGRAM
            #pragma vertex vert
            #pragma fragment frag
            #include "Packages/com.unity.render-pipelines.universal/ShaderLibrary/Core.hlsl"

            CBUFFER_START(UnityPerMaterial)
            half4 _Color; half _Strength; float _Ripple;
            CBUFFER_END
            TEXTURE2D(_ReflectionTex); SAMPLER(sampler_ReflectionTex);

            struct A { float4 pos : POSITION; };
            struct V { float4 pos : SV_POSITION; float4 screen : TEXCOORD0; float3 world : TEXCOORD1; };

            V vert (A i)
            {
                V o;
                o.world = TransformObjectToWorld(i.pos.xyz);
                o.pos = TransformWorldToHClip(o.world);
                o.screen = ComputeScreenPos(o.pos);
                return o;
            }

            half4 frag (V i) : SV_Target
            {
                float2 uv = i.screen.xy / i.screen.w;
                uv.x = 1.0 - uv.x; // пара к зеркалу по X в PlanarReflection
                float t = _Time.y;
                uv += _Ripple * float2(sin(i.world.z * 14 + t * 1.3), cos(i.world.x * 11 + t));
                half3 refl = SAMPLE_TEXTURE2D(_ReflectionTex, sampler_ReflectionTex, uv).rgb;
                half3 view = normalize(GetWorldSpaceViewDir(i.world));
                half fresnel = lerp(0.35, 1.0, pow(1.0 - saturate(view.y), 3));
                return half4(lerp(_Color.rgb, refl, _Strength * fresnel), 1);
            }
            ENDHLSL
        }
    }
}
