using UnityEngine;

public class MenuTutorial : MonoBehaviourExt
{
	public void OnActionRoot()
	{
		base.gameObject.SendMessage("OnAction", base.gameObject, SendMessageOptions.DontRequireReceiver);
	}
}
