using UnityEngine;

namespace Horizonte.Presentation
{
    /// <summary>
    /// The arms and legs of a detailed person (see <see cref="Figures"/>): they swing in step while walking, only while
    /// the detailed figure is the one on screen.
    /// </summary>
    public sealed class Gait : MonoBehaviour
    {
        public Transform ArmL, ArmR, LegL, LegR;
        /// <summary>The arm that holds the axe, for lumberjacks.</summary>
        public Transform AxeArm;
        public Renderer Torso;
        float last = float.NaN;

        /// <summary>Swings the limbs to a point of the stride (phase in radians); amount 0 stands still.</summary>
        public void Stride(float phase, float amount)
        {
            if (Torso == null || !Torso.isVisible) return;
            float s = Mathf.Sin(phase) * amount;
            if (s == last) return;
            last = s;
            LegL.localRotation = Quaternion.Euler(s * 26, 0, 0);
            LegR.localRotation = Quaternion.Euler(-s * 26, 0, 0);
            ArmL.localRotation = Quaternion.Euler(-s * 20, 0, 0);
            ArmR.localRotation = Quaternion.Euler(s * 20, 0, 0);
        }

        /// <summary>Raises the axe arm by an angle (degrees about X, negative is up and forward), legs still.</summary>
        public void Hold(float angle)
        {
            Stride(0, 0);
            if (AxeArm != null && Torso != null && Torso.isVisible) AxeArm.localRotation = Quaternion.Euler(angle, 0, 0);
        }
    }
}
