using System;
using UnityEngine;

[Serializable]
[ExecuteInEditMode]
public class UIRelativeContentObject : UIRelative
{
	private Transform tr;

	private UITable uiTable;

	private Vector3 tempPosition;

	public virtual void OnEnable()
	{
		tr = transform;
		if (target != null)
		{
			tempPosition = target.localPosition;
		}
		uiTable = (UITable)Misc.FindInParents(typeof(UITable), gameObject);
	}

	public override void UpdateHalf()
	{
		if (!(target != null))
		{
			return;
		}
		bool flag = false;
		Bounds bounds = NGUIMath.CalculateRelativeWidgetBounds(tr);
		Vector2 vector = new Vector2(bounds.size.x * tr.localScale.x, bounds.size.y * tr.localScale.y);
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
			float x = maxWidth - padding.x;
			Vector3 localScale = target.localScale;
			float num2 = (localScale.x = x);
			Vector3 vector2 = (target.localScale = localScale);
		}
		if (target.localScale.x != num && change.x)
		{
			float x2 = num;
			Vector3 localScale2 = target.localScale;
			float num3 = (localScale2.x = x2);
			Vector3 vector4 = (target.localScale = localScale2);
			flag = true;
		}
		if (target.localScale.y != vector.y + padding.y && change.y)
		{
			float y = vector.y + padding.y;
			Vector3 localScale3 = target.localScale;
			float num4 = (localScale3.y = y);
			Vector3 vector6 = (target.localScale = localScale3);
			flag = true;
		}
		float num5 = tempPosition.x;
		float num6 = tempPosition.y;
		if (marginAuto)
		{
			if (change.x)
			{
				num5 += vector.x / 2f;
			}
			if (change.y)
			{
				num6 += vector.y / 2f;
			}
		}
		if (margin != Vector2.zero)
		{
			if (change.x)
			{
				num5 += margin.x;
			}
			if (change.y)
			{
				num6 += margin.y;
			}
		}
		if (marginAuto || margin != Vector2.zero)
		{
			if (change.x && target.localPosition.x != num5)
			{
				float x3 = num5;
				Vector3 localPosition = target.localPosition;
				float num7 = (localPosition.x = x3);
				Vector3 vector8 = (target.localPosition = localPosition);
				flag = true;
			}
			if (change.y && target.localPosition.y != num6)
			{
				float y2 = num6;
				Vector3 localPosition2 = target.localPosition;
				float num8 = (localPosition2.y = y2);
				Vector3 vector10 = (target.localPosition = localPosition2);
				flag = true;
			}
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
