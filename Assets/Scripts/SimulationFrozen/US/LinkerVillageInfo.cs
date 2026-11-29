using System;
using Boo.Lang;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class LinkerVillageInfo : MonoBehaviourExt
{
	public UILabel title;

	public UILabel description;

	public UISprite icon;

	public GameObject upgradeContainer;

	public UILabel upgradeButtonLabel;

	public UILabel upgradeLabel;

	public UIRelativeContent upgradeButtonLabelContent;

	public GameObject buttonEnabled;

	public GameObject buttonDisabled;

	public ICallable OnEvent;

	private Transform tr;

	private bool correctPositionBool;

	public bool canCorrectPosition;

	public LinkerVillageInfo()
	{
		canCorrectPosition = true;
	}

	public virtual void Start()
	{
		tr = transform;
		if (upgradeButtonLabelContent == null)
		{
			upgradeButtonLabelContent = ((UIRelativeContent)upgradeButtonLabel.GetComponent(typeof(UIRelativeContent))) as UIRelativeContent;
		}
	}

	public virtual void onEvent(GameObject castObject)
	{
		if (!RuntimeServices.EqualityOperator(OnEvent, null))
		{
			OnEvent.Call(new object[0]);
		}
		correctPosition();
	}

	public virtual void setUpgrade(bool state)
	{
		if (upgradeContainer != null)
		{
			upgradeContainer.SetActive(state);
		}
		if (buttonEnabled != null && buttonDisabled != null)
		{
			if (state)
			{
				upgradeButtonLabelContent.target = buttonEnabled.transform;
			}
			else
			{
				upgradeButtonLabelContent.target = buttonDisabled.transform;
			}
		}
		correctPosition();
	}

	public virtual void setActiveUpgrade(bool state)
	{
		if (buttonEnabled != null)
		{
			buttonEnabled.SetActive(state);
		}
		if (buttonDisabled != null)
		{
			buttonDisabled.SetActive(!state);
		}
		correctPosition();
	}

	public virtual void setIcon(string spriteName)
	{
		if (icon != null)
		{
			icon.spriteName = spriteName;
		}
		correctPosition();
	}

	public virtual void setTitle(string text)
	{
		if (title != null)
		{
			title.text = text;
		}
		correctPosition();
	}

	public virtual void setDescription(string text)
	{
		if (description != null)
		{
			description.text = text;
		}
		correctPosition();
	}

	public virtual void setUpgradeTitle(string text)
	{
		if (upgradeButtonLabel != null)
		{
			upgradeButtonLabel.text = text;
		}
		correctPosition();
	}

	public virtual void setUpgradeDescription(string text)
	{
		if (upgradeLabel != null)
		{
			upgradeLabel.text = text;
		}
		correctPosition();
	}

	public virtual void onShow()
	{
		correctPositionBool = true;
	}

	public virtual void onHide()
	{
		correctPositionBool = false;
	}

	public virtual void Update()
	{
		if (correctPositionBool)
		{
			correctPosition();
		}
	}

	private void correctPosition()
	{
		if (canCorrectPosition)
		{
			Bounds bounds = NGUIMath.CalculateRelativeWidgetBounds(tr);
			int num = -300;
			Vector3 localPosition = tr.localPosition;
			float num2 = (localPosition.x = num);
			Vector3 vector = (tr.localPosition = localPosition);
			float y = bounds.size.y / 2f;
			Vector3 localPosition2 = tr.localPosition;
			float num3 = (localPosition2.y = y);
			Vector3 vector3 = (tr.localPosition = localPosition2);
		}
	}
}
