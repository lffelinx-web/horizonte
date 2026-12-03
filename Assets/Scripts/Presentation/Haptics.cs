using System.Runtime.InteropServices;

namespace Horizonte.Presentation
{
    /// <summary>A light tap felt in the hand on the iPhone; nothing elsewhere.</summary>
    public static class Haptics
    {
#if UNITY_IOS && !UNITY_EDITOR
        [DllImport("__Internal")] static extern void HorizonteHapticTap();
        public static void Tap() => HorizonteHapticTap();
#else
        public static void Tap() { }
#endif
    }
}
