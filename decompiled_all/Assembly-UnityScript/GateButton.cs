using System;
using UnityEngine;

[Serializable]
public class GateButton : MonoBehaviourExt
{
	public int index;

	public bool iconOnDisabled;

	public ButtonLinks[] buttons;

	public UILabel title;

	public UILabel description;

	public GameObject buildLock;

	private ButtonLinks[] currentLink;

	private int selectedIndex;

	private int activated;

	private int lastCost;

	public GateButton()
	{
		iconOnDisabled = true;
		currentLink = buttons;
	}

	private ButtonLinks link()
	{
		if (currentLink == null)
		{
			currentLink = buttons;
		}
		return currentLink[selectedIndex];
	}

	private void setBranch(UnitDataBranchItem unit)
	{
		StorageBranch storageBranch = link().button.GetComponentsInChildren(typeof(StorageBranch), includeInactive: true)[0] as StorageBranch;
		if ((bool)storageBranch)
		{
			storageBranch.setValue(unit);
		}
	}

	public virtual void init(int index, UnitDataBranchItem unit)
	{
		link().initUI();
		UnityEngine.Object.Destroy(((UIPanel)GetComponent(typeof(UIPanel))) as UIPanel);
		if (unit != null)
		{
			setBranch(unit);
		}
	}

	public virtual void setTitle(string text)
	{
		if ((bool)title)
		{
			title.text = text;
		}
	}

	public virtual void setDescription(string text)
	{
		if ((bool)description)
		{
			description.text = text;
		}
	}

	public virtual int getCost()
	{
		return lastCost;
	}

	public virtual void setCost(int wood)
	{
		lastCost = wood;
		if (wood <= 0)
		{
			if ((bool)link().ui.label)
			{
				link().ui.label.text = string.Empty;
			}
		}
		else if ((bool)link().ui.label)
		{
			link().ui.label.text = wood.ToString();
		}
	}

	public virtual void setIcon(string spriteName)
	{
		link().ui.button.spriteName = spriteName;
		if (iconOnDisabled)
		{
			link().ui.disabled.spriteName = spriteName;
		}
	}

	public virtual void setActive()
	{
		if (activated != 1)
		{
			activated = 1;
			(((ItemWindow)GetComponent(typeof(ItemWindow))) as ItemWindow).updateLight();
			if ((bool)link().button)
			{
				link().button.gameObject.SetActive(value: true);
			}
			if ((bool)link().disabled)
			{
				link().disabled.gameObject.SetActive(value: false);
			}
		}
	}

	public virtual void setInactive()
	{
		if (activated != 2)
		{
			activated = 2;
			(((ItemWindow)GetComponent(typeof(ItemWindow))) as ItemWindow).updateLight();
			if ((bool)link().button)
			{
				link().button.gameObject.SetActive(value: false);
			}
			if ((bool)link().disabled)
			{
				link().disabled.gameObject.SetActive(value: true);
			}
		}
	}

	public virtual bool isActive()
	{
		return activated == 1;
	}

	public virtual void lockBuild()
	{
		if (buildLock != null)
		{
			buildLock.SetActive(value: true);
		}
	}

	public virtual void unlockBuild()
	{
		if (buildLock != null)
		{
			buildLock.SetActive(value: false);
		}
	}

	public virtual void hide()
	{
		link().container.gameObject.SetActive(value: false);
	}

	public virtual void show()
	{
		link().container.gameObject.SetActive(value: true);
	}
}
