// HOLY SHIELD - Dotmoss. Runs the shield: states, impacts, energy, full activation, colours, presets, memory.
using System.Collections;
using System.Collections.Generic;
using NUnit.Framework;
using UnityEngine;
using UnityEngine.TestTools;

namespace Dotmoss.HolyShield.Tests
{
    public sealed class HolyShieldPlayTests
    {
        HolyShieldController shield; GameObject camera, holder; Camera eye; RenderTexture picture; static GameObject source; readonly List<string> log = new List<string>();

        static GameObject Prefab()
        {
            #if UNITY_EDITOR
            if (!source) source = UnityEditor.AssetDatabase.LoadAssetAtPath<GameObject>(UnityEditor.AssetDatabase.GUIDToAssetPath(UnityEditor.AssetDatabase.FindAssets("HolyShield_High t:Prefab")[0]));
            #endif
            return source;
        }

        [UnitySetUp] public IEnumerator Up()
        {
            Time.captureDeltaTime = 1f / 30f; camera = new GameObject("Camera"); camera.AddComponent<Camera>(); camera.transform.position = new Vector3(0, 2, -10); picture = new RenderTexture(320, 180, 24); eye = camera.GetComponent<Camera>(); eye.targetTexture = picture; eye.enabled = false; eye.clearFlags = CameraClearFlags.SolidColor; eye.backgroundColor = Color.black; holder = Object.Instantiate(Prefab()); shield = holder.GetComponent<HolyShieldController>(); log.Clear();
            shield.Activated += _ => log.Add("activated"); shield.Deactivated += _ => log.Add("deactivated"); shield.OverdriveStarted += _ => log.Add("overdrive"); shield.OverdriveEnded += _ => log.Add("overdrive end"); shield.Impacted += (_, i) => log.Add("impact"); shield.Purified += (_, e) => log.Add("purified"); yield return Wait(1.6f);
        }
        [TearDown] public void Down() { Time.captureDeltaTime = 0f; Object.Destroy(holder); Object.Destroy(camera); Object.Destroy(picture); LogAssert.NoUnexpectedReceived(); }

        // draws every frame, also in batch mode, so that the tests cover what only runs on screen
        IEnumerator Wait(float seconds) { for (float t = 0f; t < seconds; t += Time.deltaTime) { eye.Render(); yield return null; } }
        float Brightness() { eye.Render(); var t = new Texture2D(320, 180, TextureFormat.RGB24, false); RenderTexture.active = picture; t.ReadPixels(new Rect(0, 0, 320, 180), 0, 0); RenderTexture.active = null; float sum = 0f; foreach (var c in t.GetPixels()) sum += c.grayscale; Object.Destroy(t); return sum / (320 * 180); }
        int Count(string what) => log.FindAll(x => x == what).Count;
        bool Hit(Vector3 side, float strength = 1f) => shield.RegisterImpact(shield.SurfacePoint(side), -side, strength);

        [UnityTest] public IEnumerator DrawsShieldImpactsAndParticles()
        {
            foreach (ShieldQuality q in System.Enum.GetValues(typeof(ShieldQuality)))
            {
                shield.Quality = q; yield return Wait(0.2f); Assert.IsTrue(shield.parts.body.isVisible); float calm = Brightness(); Assert.Greater(calm, 0.01f, q + ": nothing to see"); Assert.Less(calm, 0.6f); Hit(Vector3.back); Hit(Vector3.left); yield return Wait(0.15f); Assert.Greater(Brightness(), calm, q + ": no answer to a hit");
                Assert.Greater(shield.parts.sparks.particleCount, 0); Assert.Greater(shield.parts.flash.particleCount, 0); Assert.Greater(shield.parts.wisps.particleCount, 0); yield return Wait(3.2f);
            }
            shield.DeactivateShield(); yield return Wait(4.5f); Assert.Less(Brightness(), 0.002f, "something is left on the screen");
        }

        [UnityTest] public IEnumerator ActivatesAndDeactivates()
        {
            Assert.AreEqual(ShieldState.Active, shield.State); Assert.AreEqual(1, Count("activated")); shield.DeactivateShield(); Assert.AreEqual(ShieldState.Deactivating, shield.State); Assert.IsFalse(Hit(Vector3.up), "a shield that is off takes no hits"); yield return Wait(1.1f);
            Assert.AreEqual(ShieldState.Inactive, shield.State); Assert.AreEqual(1, Count("deactivated")); Assert.IsFalse(shield.parts.body.enabled); shield.ActivateShield(); Assert.AreEqual(ShieldState.Activating, shield.State); yield return Wait(1.6f); Assert.AreEqual(2, Count("activated")); Assert.IsTrue(shield.parts.body.enabled);
        }

        [UnityTest] public IEnumerator TakesImpactsFromEverySide()
        {
            int n = 0; foreach (var d in new[] { Vector3.left, Vector3.right, Vector3.forward, Vector3.back, Vector3.up, new Vector3(1, 1, 1), new Vector3(0, -1, 0) }) { Assert.IsTrue(Hit(d)); n++; } yield return null; Assert.AreEqual(n, shield.ActiveImpacts); Assert.AreEqual(n, Count("impact")); yield return Wait(3.2f); Assert.AreEqual(0, shield.ActiveImpacts, "all impacts fade");
        }

        [UnityTest] public IEnumerator SurvivesTooManyImpacts()
        {
            for (int i = 0; i < 500; i++) Assert.IsTrue(Hit(Random.onUnitSphere, Random.value * 2f + 0.01f)); yield return null; Assert.AreEqual(HolyShieldController.MaxImpacts, shield.ActiveImpacts); shield.SetQualityPreset(ShieldQuality.Low); yield return null; Assert.LessOrEqual(shield.ActiveImpacts, 8);
        }

        [UnityTest] public IEnumerator RefusesNonsense()
        {
            Assert.IsFalse(shield.RegisterImpact(new Vector3(float.NaN, 0, 0), Vector3.up)); Assert.IsFalse(shield.RegisterImpact(Vector3.up, Vector3.up, 0f)); Assert.IsFalse(shield.RegisterImpact(Vector3.up, Vector3.up, float.NaN)); Assert.IsTrue(shield.RegisterImpact(shield.Center, Vector3.zero)); shield.SetEnergy(float.NaN); Assert.AreEqual(0f, shield.GetEnergy()); yield return null;
        }

        [UnityTest] public IEnumerator FollowsMovementRotationAndScale()
        {
            holder.transform.SetPositionAndRotation(new Vector3(40, -7, 12), Quaternion.Euler(20, 130, -35)); holder.transform.localScale = new Vector3(2, 3, 2); yield return null;
            foreach (var d in new[] { Vector3.left, Vector3.up, new Vector3(0.3f, 0.5f, -0.8f) }) { Vector3 side = holder.transform.TransformDirection(d.normalized), from = shield.Center + side * 60f; Assert.IsTrue(shield.Raycast(new Ray(from, -side), out var p, out var n)); Vector3 q = holder.transform.InverseTransformPoint(p) - holder.transform.InverseTransformPoint(shield.Center); Assert.AreEqual(shield.shape.radius, q.magnitude, 0.01f); Assert.Greater(Vector3.Dot(n, side), 0.3f); Assert.IsTrue(shield.RegisterImpact(p, -side)); } yield return null; Assert.AreEqual(3, shield.ActiveImpacts);
        }

        [UnityTest] public IEnumerator PurificationFillsTheEnergy()
        {
            shield.overdrive.automatic = false; Hit(Vector3.left); Hit(Vector3.right); yield return Wait(4f); Assert.AreEqual(2f * shield.purification.energyPerImpact, shield.GetEnergy(), 0.01f); Assert.AreEqual(2, Count("purified"));
            float before = shield.GetEnergy(); shield.DeactivatePurification(); Hit(Vector3.left); yield return Wait(4f); Assert.AreEqual(before, shield.GetEnergy(), 0.001f); shield.ActivatePurification(); shield.ResetShield(); Assert.AreEqual(0f, shield.GetEnergy()); Assert.AreEqual(0, shield.ActiveImpacts);
        }

        [UnityTest] public IEnumerator FullEnergyStartsOverdrive()
        {
            shield.overdrive.duration = 1f; shield.SetEnergy(1f); yield return Wait(0.2f); Assert.AreEqual(ShieldState.Overdrive, shield.State); Assert.IsFalse(shield.ActivateOverdrive(), "not twice"); yield return Wait(4f); Assert.AreEqual(ShieldState.Active, shield.State); Assert.AreEqual(1, Count("overdrive")); Assert.AreEqual(1, Count("overdrive end")); Assert.Less(shield.GetEnergy(), 0.01f);
        }

        [UnityTest] public IEnumerator OverdriveByCallAndInterrupted()
        {
            Assert.IsTrue(shield.ActivateOverdrive()); yield return Wait(1f); shield.DeactivateShield(); Assert.AreEqual(1, Count("overdrive end")); yield return Wait(1.2f); Assert.AreEqual(ShieldState.Inactive, shield.State); Assert.IsFalse(shield.ActivateOverdrive());
        }

        [UnityTest] public IEnumerator ColoursSizeAndPresetsWithoutNewMaterials()
        {
            foreach (ShieldQuality q in System.Enum.GetValues(typeof(ShieldQuality)))
            {
                shield.Quality = q; shield.SetShieldColor(Color.cyan); shield.SetShieldScale(5f); yield return null; Assert.AreSame(shield.parts.bodyMaterials[(int)q], shield.parts.body.sharedMaterial); Assert.AreSame(shield.parts.coronaMaterials[(int)q], shield.parts.corona.sharedMaterial); Assert.IsTrue(shield.Raycast(new Ray(shield.Center + Vector3.right * 50f, Vector3.left), out var p, out _)); Assert.AreEqual(5f, p.x, 0.01f);
            }
        }

        [UnityTest] public IEnumerator LayersCanBeSwitchedOffOneByOne()
        {
            shield.layers.corona = false; shield.layers.orbits = false; shield.layers.light = false; yield return null; yield return null; Assert.IsFalse(shield.parts.corona.enabled); Assert.IsFalse(shield.parts.orbits.enabled); Assert.IsFalse(shield.parts.light.enabled); shield.layers.outer = shield.layers.middle = shield.layers.inner = false; yield return Wait(0.3f); shield.layers.outer = shield.layers.middle = shield.layers.inner = shield.layers.corona = true; yield return null; yield return null; Assert.IsTrue(shield.parts.corona.enabled);
        }

        [UnityTest] public IEnumerator RepeatedUseLeavesNothingBehind()
        {
            shield.surface.activationTime = shield.surface.deactivationTime = 0.05f; int textures = -1, materials = -1, objects = -1;
            for (int i = 0; i < 40; i++)
            {
                holder.SetActive(true); shield.ActivateShield(); yield return Wait(0.1f); for (int k = 0; k < 5; k++) Hit(Random.onUnitSphere); yield return Wait(0.1f); shield.DeactivateShield(); yield return Wait(0.1f); if (i % 2 == 0) holder.SetActive(false); yield return null;
                if (i == 3) { textures = Resources.FindObjectsOfTypeAll<RenderTexture>().Length; materials = Resources.FindObjectsOfTypeAll<Material>().Length; objects = Resources.FindObjectsOfTypeAll<GameObject>().Length; }
            }
            Assert.LessOrEqual(Resources.FindObjectsOfTypeAll<RenderTexture>().Length, textures); Assert.LessOrEqual(Resources.FindObjectsOfTypeAll<Material>().Length, materials); Assert.LessOrEqual(Resources.FindObjectsOfTypeAll<GameObject>().Length, objects);
        }

        [UnityTest] public IEnumerator NoGarbagePerFrame()
        {
            // the methods of the shield alone, called as Unity calls them
            var flags = System.Reflection.BindingFlags.NonPublic | System.Reflection.BindingFlags.Instance; var update = (System.Action)typeof(HolyShieldController).GetMethod("Update", flags).CreateDelegate(typeof(System.Action), shield); var late = (System.Action)typeof(HolyShieldController).GetMethod("LateUpdate", flags).CreateDelegate(typeof(System.Action), shield);
            shield.ActivateOverdrive(); for (int i = 0; i < 12; i++) Hit(Random.onUnitSphere); yield return Wait(0.7f); Assert.IsTrue(shield.parts.body.isVisible); update(); late(); long before = System.GC.GetAllocatedBytesForCurrentThread(); for (int i = 0; i < 100; i++) { update(); late(); } long after = System.GC.GetAllocatedBytesForCurrentThread();
            Assert.LessOrEqual(after - before, 0, "bytes in 100 frames");
        }

        [UnityTest] public IEnumerator ColliderHelperTurnsPhysicsIntoImpacts()
        {
            var c = holder.AddComponent<SphereCollider>(); c.isTrigger = true; c.center = new Vector3(0, 1.2f, 0); c.radius = 3f; holder.AddComponent<HolyShieldCollider>(); var ball = GameObject.CreatePrimitive(PrimitiveType.Sphere); ball.transform.position = new Vector3(-9, 1.2f, 0); var b = ball.AddComponent<Rigidbody>(); b.useGravity = false; b.linearVelocity = new Vector3(20, 0, 0); yield return Wait(0.8f); Assert.AreEqual(1, Count("impact")); Object.Destroy(ball);
        }
    }
}
