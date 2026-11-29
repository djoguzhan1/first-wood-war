using System;
using UnityEngine;

[Serializable]
[ExecuteInEditMode]
public class UIRelativeContent : UIRelative
{
	private UILabel uiLabel;

	private Transform tr;

	private UITable uiTable;

	private Vector3 tempPosition;

	public virtual void OnEnable()
	{
		tr = transform;
		uiLabel = ((UILabel)GetComponent(typeof(UILabel))) as UILabel;
		if (target != null)
		{
			tempPosition = target.localPosition;
		}
		uiTable = (UITable)Misc.FindInParents(typeof(UITable), gameObject);
	}

	public override void UpdateHalf()
	{
		if (!(target != null) || !(uiLabel != null))
		{
			return;
		}
		bool flag = false;
		Bounds bounds = NGUIMath.CalculateRelativeWidgetBounds(tr);
		Vector2 vector = new Vector2(bounds.size.x * tr.localScale.x, bounds.size.y * tr.localScale.y);
		vector.y = uiLabel.relativeSize.y * tr.localScale.y;
		uiLabel.lineWidth = 0;
		float num = vector.x + padding.x;
		if (!(num >= minWidth))
		{
			num = minWidth;
		}
		if (!(num <= maxWidth) && !(maxWidth <= 0f))
		{
			num = maxWidth;
		}
		if (!(maxWidth <= 0f) && !(num <= minWidth))
		{
			uiLabel.lineWidth = (int)(maxWidth - padding.x);
		}
		else
		{
			uiLabel.lineWidth = 0;
		}
		if (target.localScale.x != num && change.x)
		{
			float x = num;
			Vector3 localScale = target.localScale;
			float num2 = (localScale.x = x);
			Vector3 vector2 = (target.localScale = localScale);
			flag = true;
		}
		if (target.localScale.y != vector.y + padding.y && change.y)
		{
			float y = vector.y + padding.y;
			Vector3 localScale2 = target.localScale;
			float num3 = (localScale2.y = y);
			Vector3 vector4 = (target.localScale = localScale2);
			flag = true;
		}
		float num4 = tempPosition.x;
		float num5 = tempPosition.y;
		if (marginAuto)
		{
			if (change.x)
			{
				num4 += vector.x / 2f;
			}
			if (change.y)
			{
				num5 += vector.y / 2f;
			}
		}
		if (margin != Vector2.zero)
		{
			if (change.x)
			{
				num4 += margin.x;
			}
			if (change.y)
			{
				num5 += margin.y;
			}
		}
		if (change.x && target.localPosition.x != num4)
		{
			float x2 = num4;
			Vector3 localPosition = target.localPosition;
			float num6 = (localPosition.x = x2);
			Vector3 vector6 = (target.localPosition = localPosition);
			flag = true;
		}
		if (change.y && target.localPosition.y != num5)
		{
			float y2 = num5;
			Vector3 localPosition2 = target.localPosition;
			float num7 = (localPosition2.y = y2);
			Vector3 vector8 = (target.localPosition = localPosition2);
			flag = true;
		}
		if (flag && uiTable != null)
		{
			uiTable.Reposition();
		}
	}

	public virtual void Main()
	{
	}
}
