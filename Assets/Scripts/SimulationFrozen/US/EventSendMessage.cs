using System;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class EventSendMessage : MonoBehaviourExt
{
	public GameObject receiver;

	public string method;

	public EventSendMessagePhase phase;

	public EventSendMessageType type;

	public EventSendMessageCamera cameraSearch;

	public bool sendObject;

	public bool sendVector;

	public bool sendOnPause;

	public bool raycastAll;

	public bool mustBeCurrentObject;

	public bool accordingOnMask;

	public LayerMask mask;

	private MenuTutorialTrigger menuTutorialTrigger;

	[HideInInspector]
	public bool firstChecked;

	[HideInInspector]
	public RaycastHit hitFirst;

	[HideInInspector]
	public RaycastHit hitSecond;

	public EventSendMessage()
	{
		mustBeCurrentObject = true;
	}

	public virtual void Start()
	{
		if (!receiver)
		{
			receiver = gameObject;
		}
	}

	public virtual void OnEnable()
	{
		EventSend.addElement(this);
		InitMenuTutorial();
	}

	public virtual void OnDisable()
	{
		EventSend.removeElement(this);
	}

	public virtual void InitMenuTutorial()
	{
		menuTutorialTrigger = ((MenuTutorialTrigger)GetComponent(typeof(MenuTutorialTrigger))) as MenuTutorialTrigger;
	}

	public virtual void call(Vector3 point)
	{
		if (gameObject.tag != "GamePausePlay")
		{
			if (UIButtonMessage.tutorialWaitForClickOn != null && UIButtonMessage.tutorialWaitForClickOn != gameObject)
			{
				if (gameObject.tag != "TutorialEndButton")
				{
					return;
				}
			}
			else if (UIButtonMessage.tutorialWaitForClickOn != null && UIButtonMessage.tutorialWaitForClickOn == gameObject)
			{
				TutorialMessage.OnClickWaitTarget();
			}
			UIButtonMessage.tutorialWaitForClickOn = null;
		}
		if (menuTutorialTrigger != null)
		{
			if (gameObject.tag != "GamePausePlay")
			{
				UIButtonMessage.tutorialWaitForClickOn = null;
			}
			menuTutorialTrigger.OnAction();
		}
		if (type == EventSendMessageType.Drag)
		{
			receiver.SendMessage(method, new Hash
			{
				{ "gameObject", gameObject },
				{ "hitFirst", hitFirst },
				{ "hitSecond", hitSecond }
			}, SendMessageOptions.DontRequireReceiver);
		}
		else if (sendObject)
		{
			receiver.SendMessage(method, gameObject, SendMessageOptions.DontRequireReceiver);
		}
		else if (sendVector)
		{
			receiver.SendMessage(method, point, SendMessageOptions.DontRequireReceiver);
		}
		else
		{
			receiver.SendMessage(method, SendMessageOptions.DontRequireReceiver);
		}
		if (sfx != null)
		{
			sfx.OnClick();
		}
	}
}
