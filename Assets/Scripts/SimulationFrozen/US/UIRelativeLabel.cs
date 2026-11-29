using System;
using UnityEngine;

[Serializable]
[ExecuteInEditMode]
public class UIRelativeLabel : UIRelative
{
	private UILabel uiLabel;

	private Transform tr;

	public virtual void Start()
	{
		tr = transform;
		uiLabel = ((UILabel)GetComponent(typeof(UILabel))) as UILabel;
	}

	public override void UpdateHalf()
	{
		if (target != null && uiLabel != null)
		{
			Vector3 localScale = target.localScale;
			int num = Mathf.CeilToInt((localScale.y - padding.y) / tr.localScale.y);
			if (num < 1)
			{
				num = 1;
			}
			if ((float)uiLabel.lineWidth != localScale.x - padding.x && change.x)
			{
				uiLabel.lineWidth = (int)(localScale.x - padding.x);
			}
			if (uiLabel.maxLineCount != num && change.y)
			{
				uiLabel.maxLineCount = num;
			}
		}
	}

	public virtual void Main()
	{
	}
}
