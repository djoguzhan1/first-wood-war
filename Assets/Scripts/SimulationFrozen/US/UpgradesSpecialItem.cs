using System;
using UnityEngine;

[Serializable]
public class UpgradesSpecialItem : MonoBehaviourExt
{
	public UpgradesSpecialShop shop;

	public UpgradesSpecial main;

	public SpecialItemConfig item;

	public UISprite icon;

	public UILabel label;

	public UILabel labelCost;

	public UILabel header;

	public int itemNumber;

	public bool isEmpty;

	public bool isBought;

	public virtual void setEmpty(int itemNumber, bool isBought)
	{
		isEmpty = true;
		this.isBought = isBought;
		this.itemNumber = itemNumber;
		updateInfo();
	}

	private void updateInfo()
	{
		int num = PlayerPrefsExt.GetInt("Unit" + UpgradesSpecial.currentUnit.getUniqueId() + ".special.item" + itemNumber, 0);
		if (num > 0)
		{
			SpecialItemConfig specialItemConfig = SpecialConfig.getItem(num);
			if (specialItemConfig != null)
			{
				item = specialItemConfig;
				setIcon(specialItemConfig.icon);
				isEmpty = false;
			}
		}
		else if (PlayerPrefsExt.GetInt("Level10Completed", 0) == 1 && isBought)
		{
			setIcon("plus");
			isEmpty = true;
		}
		else
		{
			setIcon("empty");
			isEmpty = true;
			isBought = false;
		}
	}

	public virtual void update()
	{
		updateInfo();
		if (icon.enabled)
		{
			icon.color = new Color(1f, 1f, 1f, 0f);
			TweenColor.Begin(icon.gameObject, 1f, new Color(1f, 1f, 1f, 1f));
		}
	}

	public virtual void setCost(int cost)
	{
		labelCost.text = Localization.instance.Get("Menu65").Replace("##", cost.ToString());
	}

	public virtual void setText(string text)
	{
		label.text = text;
	}

	public virtual void setHeader(string text)
	{
		header.text = text;
	}

	public virtual void setIcon(string icon)
	{
		this.icon.spriteName = icon;
	}

	public virtual void buyItem(GameObject obj)
	{
		shop.buyItem(this);
	}

	public virtual void OnEvent(GameObject castObject)
	{
		if (isEmpty)
		{
			if (isBought)
			{
				main.ShowSpecialShop(this);
			}
		}
		else
		{
			main.ShowSpecialItem(item);
		}
	}
}
