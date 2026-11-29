using UnityEngine;

public class UIPanelExt : MonoBehaviourExt
{
	public static void Hide(GameObject go)
	{
		UIPanel panel = getPanel(go);
		if (!(panel == null) && panel.enabled)
		{
			panel.enabled = false;
		}
	}

	public static void Show(GameObject go)
	{
		UIPanel panel = getPanel(go);
		if (!(panel == null) && !panel.enabled)
		{
			panel.enabled = true;
		}
	}

	private static UIPanel getPanel(GameObject go)
	{
		return go.GetComponent<UIPanel>();
	}
}
