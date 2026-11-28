public class NutsPlayAnimation : MonoBehaviourExt
{
	private void OnLabelChanged()
	{
		if (base.particleSystem != null)
		{
			base.particleSystem.Play();
		}
		if (!(base.sfx != null))
		{
		}
	}
}
