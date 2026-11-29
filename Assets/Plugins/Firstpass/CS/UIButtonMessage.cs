using UnityEngine;

[AddComponentMenu("NGUI/Interaction/Button Message")]
public class UIButtonMessage : MonoBehaviourExt
{
	public enum Trigger
	{
		OnClick,
		OnMouseOver,
		OnMouseOut,
		OnPress,
		OnRelease,
		OnDoubleClick,
		OnCheckboxActivate
	}

	public GameObject target;

	public string functionName;

	public Trigger trigger;

	public bool includeChildren;

	private bool mStarted;

	private bool mHighlighted;

	public static GameObject tutorialWaitForClickOn;

	private MenuTutorial[] menuTutorialTrigger;

	private void Start()
	{
		mStarted = true;
	}

	private void OnActivate(bool isActive)
	{
		if (isActive && trigger == Trigger.OnCheckboxActivate)
		{
			Send();
		}
	}

	private void OnEnable()
	{
		menuTutorialTrigger = GetComponents<MenuTutorial>();
		if (mStarted && mHighlighted)
		{
			OnHover(UICamera.IsHighlighted(base.gameObject));
		}
	}

	private void OnHover(bool isOver)
	{
		if (base.enabled)
		{
			if ((isOver && trigger == Trigger.OnMouseOver) || (!isOver && trigger == Trigger.OnMouseOut))
			{
				Send();
			}
			mHighlighted = isOver;
		}
	}

	private void OnPress(bool isPressed)
	{
		if (base.enabled && ((isPressed && trigger == Trigger.OnPress) || (!isPressed && trigger == Trigger.OnRelease)))
		{
			Send();
		}
	}

	private void OnClick()
	{
		if (base.enabled && trigger == Trigger.OnClick)
		{
			Send();
		}
	}

	private void OnDoubleClick()
	{
		if (base.enabled && trigger == Trigger.OnDoubleClick)
		{
			Send();
		}
	}

	public void Send()
	{
		if (base.gameObject.tag != "GamePausePlay")
		{
			if (tutorialWaitForClickOn != null && tutorialWaitForClickOn != base.gameObject)
			{
				if (base.gameObject.tag != "TutorialEndButton")
				{
					TutorialMessage.ShowTutorialLock();
					return;
				}
			}
			else if (tutorialWaitForClickOn != null && tutorialWaitForClickOn == base.gameObject)
			{
				TutorialMessage.OnClickWaitTarget();
			}
			tutorialWaitForClickOn = null;
		}
		if (menuTutorialTrigger != null)
		{
			if (base.gameObject.tag != "GamePausePlay")
			{
				tutorialWaitForClickOn = null;
			}
			MenuTutorial[] array = menuTutorialTrigger;
			foreach (MenuTutorial menuTutorial in array)
			{
				menuTutorial.OnActionRoot();
			}
		}
		if (string.IsNullOrEmpty(functionName))
		{
			return;
		}
		if (target == null)
		{
			target = base.gameObject;
		}
		if (includeChildren)
		{
			Transform[] componentsInChildren = target.GetComponentsInChildren<Transform>();
			int j = 0;
			for (int num = componentsInChildren.Length; j < num; j++)
			{
				Transform transform = componentsInChildren[j];
				transform.gameObject.SendMessage(functionName, base.gameObject, SendMessageOptions.DontRequireReceiver);
			}
		}
		else
		{
			target.SendMessage(functionName, base.gameObject, SendMessageOptions.DontRequireReceiver);
		}
	}
}
