using System;
using UnityEngine;

[Serializable]
public class UpgradesPlatformButton : MonoBehaviourExt
{
	public UpgradesPlatformButtonUI ui;

	private PlayerResources cost;

	public bool isBought;

	public bool disabled;

	public bool canBuy;

	public bool levelLock;

	public UpgradesPlatformUnit platformUnit;

	public virtual void init(GameObject go)
	{
		UIButtonMessage uIButtonMessage = ((UIButtonMessage)go.AddComponent(typeof(UIButtonMessage))) as UIButtonMessage;
		uIButtonMessage.target = gameObject;
		uIButtonMessage.functionName = "ShowItem";
		BoxCollider boxCollider = ((BoxCollider)go.GetComponent(typeof(BoxCollider))) as BoxCollider;
		if (boxCollider == null)
		{
			boxCollider = ((BoxCollider)go.AddComponent(typeof(BoxCollider))) as BoxCollider;
			boxCollider.size = new Vector3(20f, 30f, 10f);
		}
		uIButtonMessage = null;
		uIButtonMessage = ((UIButtonMessage)platformUnit.gameObject.AddComponent(typeof(UIButtonMessage))) as UIButtonMessage;
		uIButtonMessage.target = gameObject;
		uIButtonMessage.functionName = "ShowItem";
		uIButtonMessage = null;
		BoxCollider boxCollider2 = ((BoxCollider)platformUnit.gameObject.GetComponent(typeof(BoxCollider))) as BoxCollider;
		if (boxCollider2 == null)
		{
			boxCollider2 = ((BoxCollider)platformUnit.gameObject.AddComponent(typeof(BoxCollider))) as BoxCollider;
			if (platformUnit.type == UnitDataBranchType.Unit)
			{
				boxCollider2.size = new Vector3(20f, 5f, 20f);
				boxCollider2.isTrigger = true;
			}
			if (platformUnit.type == UnitDataBranchType.Tower)
			{
				boxCollider2.size = new Vector3(35f, 10f, 20f);
				boxCollider2.isTrigger = true;
			}
		}
	}

	public virtual void setCost(PlayerResources cost)
	{
		this.cost = cost;
	}

	public virtual void setIcon(string icon)
	{
		int i = 0;
		UISprite[] icons = ui.icons;
		for (int length = icons.Length; i < length; i++)
		{
			icons[i].spriteName = icon;
		}
	}

	public virtual void ShowItem(GameObject castObject)
	{
		if (!disabled && (!(platformUnit.platform.main.currentHero != null) || !platformUnit.platform.main.currentHero.shown) && platformUnit.platform.main.currentSelectedIndex == platformUnit.index)
		{
			platformUnit.ShowItem(platformUnit.camPosition, platformUnit.camRotation);
			if (sfx != null)
			{
				sfx.Play(SFXEventBehaviour.SoundList.SoundFiles.MenuUnitUpgradeSelect);
			}
		}
	}

	public virtual void apply()
	{
		if (disabled)
		{
			ui.disabled.SetActive(value: true);
			ui.bought.SetActive(value: false);
			ui.canBuy.SetActive(value: false);
			ui.cost.SetActive(value: false);
			ui.levelLock.SetActive(value: false);
			return;
		}
		ui.disabled.SetActive(value: false);
		if (isBought)
		{
			ui.bought.SetActive(value: true);
			ui.canBuy.SetActive(value: false);
			ui.cost.SetActive(value: false);
			ui.levelLock.SetActive(value: false);
		}
		else
		{
			ui.canBuy.SetActive(value: true);
			ui.bought.SetActive(value: false);
			ui.cost.SetActive(value: true);
			if (levelLock)
			{
				ui.levelLock.SetActive(value: true);
			}
			else
			{
				ui.levelLock.SetActive(value: false);
			}
		}
		ui.uiWood.text = Localization.instance.Get("Upgrades.title.cost").Replace("##", cost.gold.ToString());
		ui.uiLevel.text = Localization.instance.Get("Upgrades.title.level").Replace("##", cost.level.ToString());
	}
}
