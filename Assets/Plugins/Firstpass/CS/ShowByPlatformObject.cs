using UnityEngine;

public class ShowByPlatformObject : MonoBehaviourExt
{
	public enum Type
	{
		All,
		iOSOnly,
		AndroidOnly,
		StandaloneOnly,
		iOSAndAndroid,
		PremiumOnly,
		NotPremium
	}

	public Type type;

	public bool destroy;

	public void Awake()
	{
		if (type != Type.All && type != Type.AndroidOnly && type != Type.iOSAndAndroid && type != Type.NotPremium)
		{
			hide();
		}
	}

	private void hide()
	{
		if (destroy)
		{
			Object.Destroy(base.gameObject);
		}
		else
		{
			base.gameObject.SetActive(value: false);
		}
	}
}
