using UnityEngine;

public class OnLabelChangeEvent : MonoBehaviourExt
{
	public GameObject target;

	private UILabel cachedLabel;

	private string lastValue = string.Empty;

	private void Start()
	{
		cachedLabel = GetComponent<UILabel>();
	}

	private void Update()
	{
		if (cachedLabel.text != lastValue)
		{
			lastValue = cachedLabel.text;
			if (target != null)
			{
				target.SendMessage("OnLabelChanged", SendMessageOptions.DontRequireReceiver);
			}
		}
	}
}
