using System;
using UnityEngine;

[Serializable]
public class LinkerCastleIcon : MonoBehaviourExt
{
	public int playerId;

	public UILabel uiLabel;

	public UISprite uiPoint;

	public UISprite road;

	public UILabel uiLabelTimer;

	public float procValue;

	private float newValue;

	public virtual void setCenter()
	{
		float x = 0f;
		Vector3 localPosition = transform.localPosition;
		float num = (localPosition.x = x);
		Vector3 vector = (transform.localPosition = localPosition);
		transform.parent.Find("Road").gameObject.SetActive(value: false);
		uiPoint.transform.gameObject.SetActive(value: false);
		transform.Find("Icon").localScale = new Vector3(45f, 55f, 1f);
		uiLabel.transform.localScale = new Vector3(30f, 30f, 1f);
	}

	public virtual void disable()
	{
		gameObject.SetActive(value: false);
	}

	public virtual void setText(int value)
	{
		if (value >= 0)
		{
			if (uiLabel.text != value.ToString())
			{
				transform.localScale = Vector3.one * 2f;
				TweenScale.Begin(gameObject, 0.5f, Vector3.one);
			}
			uiLabel.text = value.ToString();
		}
	}

	public virtual void setPoint(float value, float maxValue)
	{
		float num = (procValue = value * 100f / maxValue);
		float x = road.transform.localScale.x;
		float num2 = x / 100f * num;
		if (playerId == 1)
		{
			newValue = num2;
		}
		else
		{
			newValue = 0f - num2;
		}
		float x2 = newValue;
		Vector3 localPosition = uiPoint.transform.localPosition;
		float num3 = (localPosition.x = x2);
		Vector3 vector = (uiPoint.transform.localPosition = localPosition);
	}

	public virtual void setTimer(string val)
	{
		if (uiLabelTimer != null)
		{
			uiLabelTimer.text = val;
		}
	}
}
