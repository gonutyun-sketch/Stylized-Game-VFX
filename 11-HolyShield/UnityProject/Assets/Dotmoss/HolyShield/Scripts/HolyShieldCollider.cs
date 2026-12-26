// HOLY SHIELD - Dotmoss
using UnityEngine;

namespace Dotmoss.HolyShield
{
    /// <summary>
    /// Optional. Turns physics into impacts: put it on the shield together with a collider (trigger or solid) of about the same size.
    /// Everything on the chosen layers that touches the collider hits the shield.
    /// </summary>
    [RequireComponent(typeof(HolyShieldController)), AddComponentMenu("Dotmoss/Holy Shield Collider")]
    public sealed class HolyShieldCollider : MonoBehaviour
    {
        [Tooltip("Which layers count as attacks.")] public LayerMask layers = ~0;
        [Tooltip("Speed in units per second at which a hit has strength 1."), Min(0.01f)] public float speedForFullStrength = 25f;
        [Tooltip("Weakest and strongest hit.")] public Vector2 strengthRange = new Vector2(0.25f, 1.3f);
        HolyShieldController shield;

        void Awake() => shield = GetComponent<HolyShieldController>();

        void OnTriggerEnter(Collider other)
        {
            if ((layers & (1 << other.gameObject.layer)) == 0) return; Vector3 at = other.bounds.center, velocity = other.attachedRigidbody ? other.attachedRigidbody.linearVelocity : Vector3.zero; Hit(at, velocity);
        }

        void OnCollisionEnter(Collision collision) { if ((layers & (1 << collision.gameObject.layer)) != 0) Hit(collision.GetContact(0).point, -collision.relativeVelocity); }

        void Hit(Vector3 at, Vector3 velocity) { if (shield) shield.RegisterImpact(at, velocity, Mathf.Clamp(velocity.magnitude / Mathf.Max(speedForFullStrength, 0.01f), strengthRange.x, strengthRange.y)); }
    }
}
