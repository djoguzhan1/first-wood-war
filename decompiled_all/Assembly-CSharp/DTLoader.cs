using UnityEngine;

public class DTLoader : MonoBehaviour
{
	public DTConfigurations conf;

	private void Start()
	{
		conf.SetConfigurationAuto(this);
	}
}
