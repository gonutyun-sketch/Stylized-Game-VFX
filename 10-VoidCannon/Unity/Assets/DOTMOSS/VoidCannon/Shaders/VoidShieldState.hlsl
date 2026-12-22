// VOID CANNON - state of one shield, written by VoidShield.cs as a property block. All lengths are effect units:
// a shield with a mean half size of 1.27 always looks the same, whatever its real size is.
#ifndef DOTMOSS_VOID_SHIELD_INCLUDED
#define DOTMOSS_VOID_SHIELD_INCLUDED

#define VS_HITS 4
float4 _VSHalf;             // half size, w: squareness
float4 _VSState;            // distance the shield has unfolded, presence, heat, critical
float4 _VSState2;           // spread of the heat, time, energy at the contact, break progress
float4 _VSContact;          // contact point, w: world units per effect unit
float4 _VSOrigin;           // point the shield unfolds from, w: visibility at rest
float4 _VSHits[VS_HITS];    // recent hits: point, age in seconds
float4 _VSHitPower;         // their strength
float4 _VSBeamPos;          // a point on the axis of the beam
float4 _VSBeamDir;          // its direction, w: power
float4 _VSUp;               // world up in object space, w: heat change per second

#define VS_REVEAL   _VSState.x
#define VS_PRESENCE _VSState.y
#define VS_HEAT     _VSState.z
#define VS_CRIT     _VSState.w
#define VS_FRONT    _VSState2.x
#define VS_TIME     _VSState2.y
#define VS_ENERGY   _VSState2.z
#define VS_BREAK    _VSState2.w
#define VS_WAVE     5.2     // speed of the ripples, units per second

float3 ShieldWrap(float3 d)
{
    float k = _VSHalf.w;
    float3 a = pow(abs(d) + 1e-5, k);
    return d / pow(a.x + a.y + a.z, 1.0 / k) * _VSHalf.xyz;
}

float3 ShieldNormal(float3 p)
{
    float3 q = p / _VSHalf.xyz;
    return normalize(sign(q) * pow(abs(q) + 1e-5, _VSHalf.w - 1.0) / _VSHalf.xyz);
}
#endif
