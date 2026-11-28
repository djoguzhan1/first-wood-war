using System;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class LinkerTurretIcon : MonoBehaviourExt
{
	private Vector3 _scale;

	public GameObject panel;

	public float scaleFactorBig;

	public float scaleFactorNormal;

	public UISprite icon;

	public TextMesh lvlLabel;

	public UIFilledSprite lifes;

	public UISprite[] playersIcons;

	public EventSendMessage eventSendMessage;

	private int lastLevelId;

	public LinkerTurretIcon()
	{
		_scale = Vector3.zero;
		scaleFactorBig = 2f;
		scaleFactorNormal = 1f;
		lastLevelId = -1;
	}

	public virtual void init()
	{
		_scale = Vector3.one;
		panel = App.barsPanel3D.gameObject;
	}

	public virtual void setReceiverTag(string tag)
	{
		if (eventSendMessage != null)
		{
			eventSendMessage.gameObject.tag = tag;
		}
	}

	public virtual void setReceiver(GameObject go)
	{
		if (eventSendMessage != null)
		{
			eventSendMessage.receiver = go;
		}
	}

	public virtual void setLifes(float proc)
	{
		if (lifes != null)
		{
			lifes.fillAmount = proc / 100f;
		}
	}

	public virtual void setIcon(string spriteName)
	{
		if (icon != null)
		{
			icon.spriteName = spriteName;
		}
	}

	public virtual void hide()
	{
		if (lvlLabel != null)
		{
			lvlLabel.gameObject.SetActive(value: false);
		}
		TweenAlpha.Begin(panel, 0.5f, 0f);
	}

	public virtual void show()
	{
		if (lvlLabel != null)
		{
			lvlLabel.gameObject.SetActive(value: true);
		}
		TweenAlpha.Begin(panel, 0.5f, 1f);
	}

	public virtual void setPlayer(int playerId)
	{
		if (RuntimeServices.EqualityOperator(playersIcons, null) || playersIcons.Length <= 0)
		{
			return;
		}
		for (int i = 0; i < playersIcons.Length; i++)
		{
			if (playersIcons[i] != null)
			{
				playersIcons[i].gameObject.SetActive(value: false);
			}
		}
		if (playersIcons[playerId - 1] != null)
		{
			playersIcons[playerId - 1].gameObject.SetActive(value: true);
		}
	}

	public virtual void setLevel(int level)
	{
		if (lvlLabel != null)
		{
			lvlLabel.text = (level + 1).ToString();
		}
		tweenScale(level);
	}

	private void tweenScale(int levelId)
	{
		if (lastLevelId != levelId)
		{
			lastLevelId = levelId;
			Vector3 localScale = _scale * scaleFactorBig;
			Vector3 scale = _scale * scaleFactorNormal;
			transform.localScale = localScale;
			TweenScale.Begin(gameObject, 0.5f, scale);
		}
	}
}
