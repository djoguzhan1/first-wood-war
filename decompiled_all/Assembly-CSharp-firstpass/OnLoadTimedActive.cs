using UnityEngine;

public class OnLoadTimedActive : MonoBehaviourExt
{
	public GameObject objectToActivate;

	public void OnEnable()
	{
		GlobalEventsExt.OnLoadMenuAfter += OnLoadMenuAfter;
	}

	public void OnDisable()
	{
		GlobalEventsExt.OnLoadMenuAfter -= OnLoadMenuAfter;
	}

	public void OnLoadMenuAfter()
	{
		objectToActivate.SetActive(value: true);
	}
}
