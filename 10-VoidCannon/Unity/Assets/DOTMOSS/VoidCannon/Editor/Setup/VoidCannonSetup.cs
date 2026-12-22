// This assembly references nothing, so it still compiles in a project without URP and can tell what is missing there.
#if !DOTMOSS_VOIDCANNON_URP
using UnityEditor;
using UnityEngine;

namespace DOTMOSS.VoidCannon.Setup
{
    [InitializeOnLoad]
    static class VoidCannonSetup
    {
        static VoidCannonSetup()
        {
            const string told = "DOTMOSS.VoidCannon.Setup.Told";
            if (SessionState.GetBool(told, false)) return;
            SessionState.SetBool(told, true);
            Debug.LogError("VOID CANNON needs the Universal Render Pipeline 17 or newer (Unity 6). Install \"Universal RP\" with the Package Manager. Until then its scripts stay switched off, the rest of the project is not affected.");
        }
    }
}
#endif
