using System;
using UnityEngine;

[Serializable]
public class ButtonLinks
{
	public UIButtonLinks ui;

	public Transform container;

	public Transform button;

	public Transform disabled;

	public Transform highlight;

	public Transform label;

	public Transform openCost;

	public Transform openDisabled;

	public int cost;

	public virtual void initUI()
	{
		if ((bool)button)
		{
			ui.button = ((UISprite)button.GetComponent(typeof(UISprite))) as UISprite;
			if (!ui.button)
			{
				ui.button = ((UISprite)(button.GetComponentsInChildren(typeof(EmptyFlag1), includeInactive: true)[0] as EmptyFlag1).GetComponent(typeof(UISprite))) as UISprite;
			}
		}
		if ((bool)disabled)
		{
			ui.disabled = ((UISprite)disabled.GetComponent(typeof(UISprite))) as UISprite;
			if (!ui.disabled)
			{
				ui.disabled = ((UISprite)(disabled.GetComponentsInChildren(typeof(EmptyFlag1), includeInactive: true)[0] as EmptyFlag1).GetComponent(typeof(UISprite))) as UISprite;
			}
		}
		if ((bool)highlight)
		{
			ui.highlight = ((UISprite)highlight.GetComponent(typeof(UISprite))) as UISprite;
		}
		if ((bool)label)
		{
			ui.label = ((UILabel)label.GetComponent(typeof(UILabel))) as UILabel;
		}
		if ((bool)openCost)
		{
			ui.openCost = ((UILabel)openCost.GetComponentInChildren(typeof(UILabel))) as UILabel;
			Component[] componentsInChildren = openCost.GetComponentsInChildren(typeof(EmptyFlag1), includeInactive: true);
			if (componentsInChildren.Length > 0)
			{
				ui.openButton = ((UISprite)(componentsInChildren[0] as EmptyFlag1).GetComponent(typeof(UISprite))) as UISprite;
				ui.openDisabled = ((UISprite)(componentsInChildren[1] as EmptyFlag1).GetComponent(typeof(UISprite))) as UISprite;
			}
		}
	}
}
