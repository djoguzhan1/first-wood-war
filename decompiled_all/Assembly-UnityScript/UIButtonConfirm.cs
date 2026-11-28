using System;
using UnityEngine;

[Serializable]
public class UIButtonConfirm : MonoBehaviourExt
{
	public UISprite button;

	public GameObject yes;

	public GameObject no;

	public GameObject @lock;

	public AnimationCurve curve;

	private bool show;

	public virtual void Start()
	{
		yes.transform.localScale = Vector3.zero;
		yes.transform.localPosition = Vector3.zero;
		no.transform.localScale = Vector3.zero;
		no.transform.localPosition = Vector3.zero;
		(((BoxCollider)@lock.GetComponent(typeof(BoxCollider))) as BoxCollider).enabled = false;
		show = false;
	}

	public virtual void onDo(GameObject castObj)
	{
		if (!show)
		{
			show = true;
			Vector2 vector = NGUIMath.CalculateRelativeWidgetBounds(button.transform).size;
			Vector3 zero = Vector3.zero;
			vector.x *= button.transform.localScale.x;
			vector.y *= button.transform.localScale.y;
			zero.x = vector.x / 2f;
			zero.y = vector.y / 2f;
			TweenPosition.Begin(yes, 0.3f, zero, curve);
			yes.transform.localScale = Vector3.zero;
			TweenScale.Begin(yes, 0.3f, Vector3.one);
			zero.x = (0f - vector.x) / 2f;
			zero.y = vector.y / 2f;
			TweenPosition.Begin(no, 0.3f, zero, curve);
			no.transform.localScale = Vector3.zero;
			TweenScale.Begin(no, 0.3f, Vector3.one);
			(((BoxCollider)@lock.GetComponent(typeof(BoxCollider))) as BoxCollider).enabled = true;
		}
	}

	public virtual void doNo(GameObject castObj)
	{
		hide();
	}

	public virtual void doYes(GameObject castObj)
	{
		hide();
		(((UIButtonMessage)GetComponent(typeof(UIButtonMessage))) as UIButtonMessage).Send();
	}

	private void hide()
	{
		if (show)
		{
			show = false;
			TweenPosition.Begin(yes, 0.3f, Vector3.zero, curve);
			TweenScale.Begin(yes, 0.2f, Vector3.zero);
			TweenPosition.Begin(no, 0.3f, Vector3.zero, curve);
			TweenScale.Begin(no, 0.2f, Vector3.zero);
			(((BoxCollider)@lock.GetComponent(typeof(BoxCollider))) as BoxCollider).enabled = false;
		}
	}
}
