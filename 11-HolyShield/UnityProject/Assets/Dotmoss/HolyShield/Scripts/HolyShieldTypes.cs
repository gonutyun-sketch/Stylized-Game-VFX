// HOLY SHIELD - Dotmoss
using System;
using UnityEngine;
using UnityEngine.Events;

namespace Dotmoss.HolyShield
{
    public enum ShieldQuality { Low, Medium, High }
    public enum ShieldForm { Dome, Sphere }
    public enum ShieldState { Inactive, Activating, Active, Overdrive, Deactivating }

    /// <summary>One magical hit. Only position and strength are needed; everything else has a sensible default (see <see cref="At"/>).</summary>
    [Serializable]
    public struct ShieldImpact
    {
        [Tooltip("Where the shield is hit, in world space. The point is projected onto the surface.")] public Vector3 position;
        [Tooltip("Flight direction of the attack in world space. Zero: straight towards the centre.")] public Vector3 direction;
        [Tooltip("1 is a heavy blow, 0.3 a light one, 2 the maximum.")] public float strength;
        [Tooltip("Size of the hit in world units. 0: follows from the strength.")] public float radius;
        [Tooltip("Colour of the attacking energy. Alpha 0: the default attack colour of the shield.")] public Color color;
        [Tooltip("Seconds until the shield has recovered. 0: the default of the shield.")] public float duration;

        public static ShieldImpact At(Vector3 position, Vector3 direction, float strength = 1f) => new ShieldImpact { position = position, direction = direction, strength = strength };
    }

    [Serializable]
    public sealed class ShapeSettings
    {
        [Tooltip("Dome: stands on the ground, the pivot is on the ground. Sphere: closed all around, the pivot is the centre.")] public ShieldForm form = ShieldForm.Dome;
        [Tooltip("Horizontal radius in units of this object. The scale of the object works as well."), Range(0.1f, 100f)] public float radius = 3f;
        [Tooltip("Height of the shape compared with a round one. 1: round, less: flat, more: tall."), Range(0.4f, 2.5f)] public float domeHeight = 1f;
        [Tooltip("How far the centre of a dome lies above the ground, as a share of its height. 0: half a ball, 0.4: the bulging dome of the film."), Range(0f, 0.8f)] public float domeLift = 0.40f;
    }

    [Serializable]
    public sealed class ColorSettings
    {
        [Tooltip("Dense, hot energy: platinum white."), ColorUsage(false, true)] public Color baseColor = new Color(1f, 0.965f, 0.90f);
        [Tooltip("Thin energy: champagne gold."), ColorUsage(false, true)] public Color secondaryColor = new Color(1f, 0.86f, 0.68f);
        [Tooltip("Purified energy."), ColorUsage(false, true)] public Color purifiedColor = new Color(1f, 0.84f, 0.55f);
        [Tooltip("Colour of attacks that do not bring their own."), ColorUsage(false, true)] public Color attackColor = new Color(0.62f, 0.34f, 1f);
        [Tooltip("Visibility of the whole shield."), Range(0f, 1f)] public float opacity = 1f;
        [Tooltip("Brightness. Values above 1 feed the bloom of the camera."), Range(0f, 5f)] public float emission = 1f;
    }

    [Serializable]
    public sealed class LayerSettings
    {
        [Tooltip("Thin skins of light that race around the shield, discharges, edge.")] public bool outer = true;
        [Tooltip("The mantle of folded plasma.")] public bool middle = true;
        [Tooltip("Upright veils of quiet light inside.")] public bool inner = true;
        [Tooltip("Streamers on the outline.")] public bool corona = true;
        [Tooltip("Two thin orbits around the shield.")] public bool orbits = true;
        [Tooltip("Small lightning on the surface.")] public bool discharges = true;
        [Tooltip("A point light without shadows, so that the shield lights its surroundings.")] public bool light = true;
        [Tooltip("Strength of that light."), Range(0f, 5f)] public float lightIntensity = 1f;
    }

    [Serializable]
    public sealed class SurfaceSettings
    {
        [Tooltip("How much matter the middle layer holds."), Range(0f, 2f)] public float plasmaDensity = 1f;
        [Tooltip("Speed at which the energy circulates."), Range(0f, 5f)] public float flowSpeed = 1f;
        [Tooltip("How strongly the surface is folded and moves."), Range(0f, 2f)] public float noiseStrength = 1f;
        [Tooltip("Seconds to build up."), Range(0f, 10f)] public float activationTime = 1.4f;
        [Tooltip("Seconds to dissolve."), Range(0f, 10f)] public float deactivationTime = 0.9f;
    }

    [Serializable]
    public sealed class ImpactSettings
    {
        [Tooltip("Speed of the wave that runs across the surface."), Range(0.1f, 5f)] public float waveSpeed = 1f;
        [Tooltip("How far the wave runs. 1: around the whole shield."), Range(0.1f, 1.5f)] public float waveRange = 1f;
        [Tooltip("How deep the surface is pressed in."), Range(0f, 2f)] public float deformation = 1f;
        [Tooltip("How fast the dent swings back."), Range(0.2f, 4f)] public float recoverySpeed = 1f;
        [Tooltip("Seconds until an impact has faded completely."), Range(0.3f, 10f)] public float duration = 3f;
        [Tooltip("Impacts alive at the same time. The quality preset may lower this further. The faintest one makes room for a new one."), Range(1, HolyShieldController.MaxImpacts)] public int maximum = 24;
    }

    [Serializable]
    public sealed class CoronaSettings
    {
        [Tooltip("Length of the streamers."), Range(0f, 3f)] public float size = 1f;
        [Tooltip("How closely they stand."), Range(0f, 2f)] public float density = 1f;
    }

    [Serializable]
    public sealed class PurificationSettings
    {
        [Tooltip("Divine Purification: absorbed magic turns into holy energy.")] public bool enabled = true;
        [Tooltip("Energy (0..1) that an impact of strength 1 yields."), Range(0f, 1f)] public float energyPerImpact = 0.14f;
        [Tooltip("How fast the absorbed energy arrives."), Range(0.1f, 5f)] public float absorptionSpeed = 1f;
        [Tooltip("Energy lost per second."), Range(0f, 1f)] public float energyDecay = 0f;
        [Tooltip("How much stored energy strengthens the look of the shield."), Range(0f, 1f)] public float reinforcement = 1f;
    }

    [Serializable]
    public sealed class OverdriveSettings
    {
        [Tooltip("Start by itself when the energy is full.")] public bool automatic = true;
        [Tooltip("The energy is used up while it lasts.")] public bool consumeEnergy = true;
        [Tooltip("Seconds at full power."), Range(0.2f, 60f)] public float duration = 5f;
        [Tooltip("Strength of the outburst."), Range(0f, 2f)] public float intensity = 1f;
        [Tooltip("Reach of the corona and of the wave."), Range(0.2f, 3f)] public float size = 1f;
        [Tooltip("Colour of the released energy."), ColorUsage(false, true)] public Color color = new Color(1f, 0.86f, 0.60f);
    }

    [Serializable]
    public sealed class ParticleSettings
    {
        [Tooltip("Amount of all particles. 0: none."), Range(0f, 3f)] public float amount = 1f;
        [Tooltip("Motes that drift around the shield all the time.")] public bool ambient = true;
    }

    [Serializable] public sealed class ImpactEvent : UnityEvent<ShieldImpact> { }
    [Serializable] public sealed class EnergyEvent : UnityEvent<float> { }

    [Serializable]
    public sealed class ShieldEvents
    {
        public UnityEvent onActivated = new UnityEvent(), onDeactivated = new UnityEvent();
        public ImpactEvent onImpact = new ImpactEvent();
        [Tooltip("Energy gained from one purified impact.")] public EnergyEvent onPurified = new EnergyEvent();
        [Tooltip("Stored energy, whenever it changes.")] public EnergyEvent onEnergyChanged = new EnergyEvent();
        public UnityEvent onOverdriveStarted = new UnityEvent(), onOverdriveEnded = new UnityEvent();
    }
}
