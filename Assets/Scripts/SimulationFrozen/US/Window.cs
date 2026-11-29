using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class Window : WindowExt
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_doContentTween_00241422 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal UITweener _0024uit_00241423;

			internal IEnumerator _0024_0024iterator_00241115_00241424;

			internal bool _0024forward_00241425;

			internal Window _0024self__00241426;

			public _0024(bool forward, Window self_)
			{
				_0024forward_00241425 = forward;
				_0024self__00241426 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024self__00241426.tweenDirection = _0024forward_00241425;
					if (_0024self__00241426.forwardTween != _0024forward_00241425)
					{
						_0024uit_00241423 = null;
						_0024_0024iterator_00241115_00241424 = _0024self__00241426.tweenObject.gameObject.GetComponents(typeof(UITweener)).GetEnumerator();
						while (_0024_0024iterator_00241115_00241424.MoveNext())
						{
							object obj = _0024_0024iterator_00241115_00241424.Current;
							if (!(obj is UITweener))
							{
								obj = RuntimeServices.Coerce(obj, typeof(UITweener));
							}
							_0024uit_00241423 = (UITweener)obj;
							_0024uit_00241423.Play(_0024forward_00241425);
						}
					}
					_0024self__00241426.forwardTween = _0024forward_00241425;
					if (_0024self__00241426.lockObject == null)
					{
						goto case 1;
					}
					if (_0024self__00241426.forwardTween)
					{
						_0024self__00241426.lockProcedure(imm: false);
						goto IL_0168;
					}
					TweenColor.Begin(_0024self__00241426.lockObject.gameObject, 0.5f, new Color32(0, 0, 0, 0));
					result = (Yield(2, new WaitForSeconds(0.5f)) ? 1 : 0);
					break;
				case 2:
					_0024self__00241426.lockObject.gameObject.SetActive(value: false);
					goto IL_0168;
				case 1:
					{
						result = 0;
						break;
					}
					IL_0168:
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal bool _0024forward_00241427;

		internal Window _0024self__00241428;

		public _0024_doContentTween_00241422(bool forward, Window self_)
		{
			_0024forward_00241427 = forward;
			_0024self__00241428 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024forward_00241427, _0024self__00241428);
		}
	}

	[HideInInspector]
	public int index;

	public GameObject closeButtonCornerContainer;

	public GameObject tweenObjectContainer;

	public UISprite mainSprite;

	public UILabel contentTextLabel;

	public GameObject headerContainer;

	public UILabel headerTextLabel;

	public UITable buttonsTable;

	public UISprite icon;

	public UIRelative relativeContent;

	public Transform lockObject;

	public Transform tweenObject;

	public bool destroyOnHide;

	public bool lockBack;

	private bool hided;

	public ICallable OnEvent;

	public ICallable OnHide;

	public ICallable OnHided;

	public ICallable OnShow;

	public GameObject[] OnShowEvents;

	public GameObject[] OnHideEvents;

	public Transform mainButton;

	public Transform cancelButton;

	public bool heroIsSomething;

	private bool contentTween;

	private Vector3 locPos;

	private Quaternion locRot;

	private Camera cam;

	private UICamera camUI;

	private bool tweenDirection;

	private bool forwardTween;

	private int buttonIndex;

	public Window()
	{
		hided = true;
	}

	public virtual void Awake()
	{
		cam = ((Camera)GetComponent(typeof(Camera))) as Camera;
		camUI = ((UICamera)GetComponent(typeof(UICamera))) as UICamera;
		if (cam != null)
		{
			gameObject.SetActive(value: false);
			camUI.enabled = false;
			cam.enabled = false;
		}
		forwardTween = false;
	}

	public virtual void init()
	{
		setBackgroundInactive();
		gameObject.SetActive(value: true);
		if (lockObject != null)
		{
			lockObject.gameObject.SetActive(value: false);
		}
		if (buttonsTable != null)
		{
			buttonsTable.Reposition();
		}
		gameObject.SetActive(value: false);
		if (cam != null)
		{
			camUI.enabled = false;
			cam.enabled = false;
		}
		forwardTween = false;
	}

	public override void show()
	{
		show(0f, imm: false);
	}

	public virtual void show(bool imm)
	{
		show(0f, imm);
	}

	public override void show(float timeToHide)
	{
		show(timeToHide, imm: false);
	}

	public virtual void show(object timeToHide)
	{
		show(float.Parse(timeToHide.ToString()), imm: false);
	}

	public virtual void show(float timeToHide, bool imm)
	{
		if (!hided)
		{
			return;
		}
		hided = false;
		if (closeButtonCornerContainer != null)
		{
			closeButtonCornerContainer.transform.localPosition = new Vector3(0f, 50f, 0f);
			TweenPosition.Begin(closeButtonCornerContainer, 0.5f, Vector3.zero, UITweener.Method.EaseInOut);
		}
		if (tweenObjectContainer != null)
		{
			tweenObjectContainer.transform.localPosition = new Vector3(0f, 100f, 0f);
			TweenPosition.Begin(tweenObjectContainer, 0.5f, Vector3.zero, UITweener.Method.EaseInOut);
		}
		forwardTween = false;
		if (!RuntimeServices.EqualityOperator(OnShow, null))
		{
			OnShow.Call(new object[0]);
		}
		gameObject.SetActive(value: true);
		if (cam != null)
		{
			camUI.enabled = true;
			cam.enabled = true;
		}
		if ((bool)buttonsTable)
		{
			buttonsTable.repositionNow = true;
		}
		locPos = tweenObject.localPosition;
		locRot = tweenObject.localRotation;
		if (!contentTween)
		{
			int i = 0;
			Component[] components = tweenObject.gameObject.GetComponents(typeof(UITweener));
			for (int length = components.Length; i < length; i++)
			{
				UnityEngine.Object.DestroyImmediate((UITweener)components[i]);
			}
			if (imm)
			{
				tweenObject.localPosition = Vector3.zero;
				tweenObject.localRotation = Quaternion.identity;
			}
			else
			{
				TweenPosition.Begin(tweenObject.gameObject, 0.5f, Vector3.zero, UITweener.Method.EaseInOut);
				TweenRotation.Begin(tweenObject.gameObject, 0.5f, Quaternion.identity, UITweener.Method.EaseInOut);
			}
			lockProcedure(imm);
		}
		else
		{
			tweenObject.localPosition = Vector3.zero;
			tweenObject.localRotation = Quaternion.identity;
		}
		if (!(timeToHide <= 0f))
		{
			StartCoroutine_Auto(InvokeIgnore(hide, timeToHide));
		}
		if (!RuntimeServices.EqualityOperator(OnShowEvents, null))
		{
			int j = 0;
			GameObject[] onShowEvents = OnShowEvents;
			for (int length2 = onShowEvents.Length; j < length2; j++)
			{
				onShowEvents[j].SendMessage("OnShow", this, SendMessageOptions.DontRequireReceiver);
			}
		}
	}

	public virtual void lockProcedure(bool imm)
	{
		if (lockObject == null)
		{
			return;
		}
		if (!lockBack)
		{
			lockObject.gameObject.SetActive(value: false);
			return;
		}
		lockObject.gameObject.SetActive(value: true);
		if (imm)
		{
			(((UIWidget)lockObject.GetComponent(typeof(UIWidget))) as UIWidget).color = new Color32(0, 0, 0, 127);
		}
		else
		{
			TweenColor.Begin(lockObject.gameObject, 0.5f, new Color32(0, 0, 0, 127));
		}
	}

	public virtual void contentWillTween()
	{
		contentTween = true;
	}

	public virtual void doContentTween()
	{
		if (!heroIsSomething)
		{
			tweenDirection = !tweenDirection;
			doContentTween(tweenDirection);
		}
	}

	public virtual void doContentTween(bool forward)
	{
		StartCoroutine(_doContentTween(forward));
	}

	private IEnumerator _doContentTween(bool forward)
	{
		return new _0024_doContentTween_00241422(forward, this).GetEnumerator();
	}

	public virtual void hideAll()
	{
		if (OnHide != null)
		{
			OnHide.Call(new object[0]);
		}
		hided = true;
		gameObject.SetActive(value: false);
		if (cam != null)
		{
			camUI.enabled = false;
			cam.enabled = false;
		}
		if (OnHided != null)
		{
			OnHided.Call(new object[0]);
		}
		forwardTween = false;
		tweenDirection = false;
		if (destroyOnHide)
		{
			destroy();
		}
	}

	public override void hide()
	{
		if (hided)
		{
			return;
		}
		hided = true;
		if (closeButtonCornerContainer != null)
		{
			closeButtonCornerContainer.transform.localPosition = Vector3.zero;
			TweenPosition.Begin(closeButtonCornerContainer, 0.5f, new Vector3(0f, 50f, 0f), UITweener.Method.EaseInOut);
		}
		if (tweenObjectContainer != null)
		{
			tweenObjectContainer.transform.localPosition = Vector3.zero;
			TweenPosition.Begin(tweenObjectContainer, 0.5f, new Vector3(0f, 100f, 0f), UITweener.Method.EaseInOut);
		}
		if (!contentTween)
		{
			UITweener uITweener = TweenPosition.Begin(tweenObject.gameObject, 0.5f, locPos, UITweener.Method.EaseInOut);
			TweenRotation.Begin(tweenObject.gameObject, 0.5f, locRot, UITweener.Method.EaseInOut);
			if (lockObject != null)
			{
				TweenColor.Begin(lockObject.gameObject, 0.5f, new Color32(0, 0, 0, 0));
			}
			uITweener.eventReceiver = gameObject;
			uITweener.callWhenFinished = "hideAll";
		}
		else
		{
			if (OnHide != null)
			{
				OnHide.Call(new object[0]);
			}
			tweenDirection = false;
			tweenObject.localPosition = locPos;
			tweenObject.localRotation = locRot;
		}
		if (!RuntimeServices.EqualityOperator(OnHideEvents, null))
		{
			int i = 0;
			GameObject[] onHideEvents = OnHideEvents;
			for (int length = onHideEvents.Length; i < length; i++)
			{
				onHideEvents[i].SendMessage("OnHide", this, SendMessageOptions.DontRequireReceiver);
			}
		}
	}

	public virtual void destroy()
	{
		if (gameObject != null)
		{
			UnityEngine.Object.Destroy(gameObject);
		}
	}

	public virtual void lockBackground()
	{
		lockBack = true;
	}

	public virtual void unlockBackground()
	{
		lockBack = false;
	}

	public virtual void hideBackground()
	{
		if (!(lockObject == null))
		{
			lockObject.gameObject.SetActive(value: false);
		}
	}

	public virtual void showBackground()
	{
		if (!(lockObject == null))
		{
			lockObject.gameObject.SetActive(value: true);
		}
	}

	public virtual void setBackgroundActive()
	{
		setBackgroundInactive();
		if (!(lockObject == null))
		{
			UIButtonMessage uIButtonMessage = (UIButtonMessage)lockObject.gameObject.AddComponent(typeof(UIButtonMessage));
			uIButtonMessage.target = gameObject;
			uIButtonMessage.functionName = "hide";
			uIButtonMessage = null;
		}
	}

	public virtual void setBackgroundInactive()
	{
		if (!(lockObject == null))
		{
			int i = 0;
			Component[] components = lockObject.GetComponents(typeof(UIButtonMessage));
			for (int length = components.Length; i < length; i++)
			{
				UnityEngine.Object.DestroyImmediate((UIButtonMessage)components[i]);
			}
		}
	}

	public virtual void changeDimensions(Vector2 size)
	{
		if (mainSprite != null)
		{
			float x = size.x;
			Vector3 localScale = mainSprite.transform.localScale;
			float num = (localScale.x = x);
			Vector3 vector = (mainSprite.transform.localScale = localScale);
			float y = size.y;
			Vector3 localScale2 = mainSprite.transform.localScale;
			float num2 = (localScale2.y = y);
			Vector3 vector3 = (mainSprite.transform.localScale = localScale2);
		}
	}

	public virtual void setMaxWidth(float value)
	{
		if (relativeContent != null)
		{
			relativeContent.maxWidth = value;
		}
	}

	public virtual void setMinWidth(float value)
	{
		if (relativeContent != null)
		{
			relativeContent.minWidth = value;
		}
	}

	public virtual void setHeader(string text)
	{
		if (!(headerTextLabel != null))
		{
			return;
		}
		if (!string.IsNullOrEmpty(text))
		{
			if (headerContainer != null)
			{
				headerContainer.SetActive(value: true);
			}
			headerTextLabel.text = text;
		}
		else if (headerContainer != null)
		{
			headerContainer.SetActive(value: false);
		}
	}

	public virtual void setText(string text)
	{
		if (contentTextLabel != null)
		{
			contentTextLabel.text = text;
		}
	}

	public virtual void setIcon(string spriteName)
	{
		if (icon != null)
		{
			icon.spriteName = spriteName;
		}
	}

	public virtual void setIconSize(float x, float y)
	{
		if (icon != null)
		{
			icon.transform.localScale = new Vector3(x, y, 1f);
		}
	}

	public virtual void onEvent(GameObject obj)
	{
		StorageButton storageButton = ((StorageButton)obj.GetComponent(typeof(StorageButton))) as StorageButton;
		if (!RuntimeServices.EqualityOperator(OnEvent, null))
		{
			OnEvent.Call(new object[2] { this, storageButton.buttonName });
		}
		if (storageButton.@event != null)
		{
			storageButton.@event.Call(new object[2] { this, storageButton.buttonName });
		}
	}

	public virtual void addButton(string name, string title, ICallable @event, Windows.ButtonStyle buttonStyle)
	{
		buttonIndex++;
		GameObject gameObject = ((GameObject)UnityEngine.Object.Instantiate(Resources.Load("Prefabs/UI/Windows/Buttons/" + buttonStyle.ToString()) as GameObject)) as GameObject;
		gameObject.transform.parent = buttonsTable.transform;
		gameObject.transform.localScale = Vector3.one;
		gameObject.transform.localPosition = Vector3.zero;
		gameObject.name = "Button" + buttonIndex;
		(((UILabel)gameObject.transform.Find("Label").GetComponent(typeof(UILabel))) as UILabel).text = title;
		Transform transform = gameObject.transform.Find("Button");
		UIButtonMessage uIButtonMessage = ((UIButtonMessage)transform.GetComponent(typeof(UIButtonMessage))) as UIButtonMessage;
		StorageButton storageButton = ((StorageButton)transform.GetComponent(typeof(StorageButton))) as StorageButton;
		uIButtonMessage.target = this.gameObject;
		storageButton.buttonName = name;
		storageButton.@event = @event;
		buttonsTable.repositionNow = true;
		gameObject = null;
	}
}
