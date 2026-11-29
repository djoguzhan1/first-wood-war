using System;
using UnityEngine;

[Serializable]
[ExecuteInEditMode]
public class UIRelativeScaleSlider : UIRelative
{
	public Transform background;

	private UISlider uiSlider;

	private BoxCollider boxCollider;

	public virtual void OnEnable()
	{
		uiSlider = ((UISlider)GetComponent(typeof(UISlider))) as UISlider;
		boxCollider = ((BoxCollider)GetComponent(typeof(BoxCollider))) as BoxCollider;
	}

	public override void UpdateHalf()
	{
		if (target != null && uiSlider != null && boxCollider != null && background != null)
		{
			Vector3 localScale = target.localScale;
			if (uiSlider.fullSize.x != localScale.x + padding.x && change.x)
			{
				float num = localScale.x + padding.x;
				float x = num - 10f;
				Vector2 fullSize = uiSlider.fullSize;
				float num2 = (fullSize.x = x);
				Vector2 vector = (uiSlider.fullSize = fullSize);
				float x2 = num;
				Vector3 size = boxCollider.size;
				float num3 = (size.x = x2);
				Vector3 vector3 = (boxCollider.size = size);
				float x3 = num / 2f;
				Vector3 center = boxCollider.center;
				float num4 = (center.x = x3);
				Vector3 vector5 = (boxCollider.center = center);
				float x4 = num;
				Vector3 localScale2 = background.localScale;
				float num5 = (localScale2.x = x4);
				Vector3 vector7 = (background.localScale = localScale2);
			}
		}
	}

	public virtual void Main()
	{
	}
}
