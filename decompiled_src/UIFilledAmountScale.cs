using System;
using UnityEngine;

[Serializable]
[ExecuteInEditMode]
public class UIFilledAmountScale : MonoBehaviourExtHalf
{
	private UIFilledSprite uiFilledSprite;

	public Transform target;

	public bool positionChange;

	public bool positionHalf;

	public float scaleMax;

	public float padding;

	public virtual void Setup()
	{
		uiFilledSprite = ((UIFilledSprite)GetComponent(typeof(UIFilledSprite))) as UIFilledSprite;
	}

	public override void UpdateHalf()
	{
		if (uiFilledSprite == null)
		{
			Setup();
		}
		if (uiFilledSprite != null && target != null)
		{
			if (positionChange)
			{
				float x = uiFilledSprite.fillAmount / ((!positionHalf) ? 1f : 2f) + padding;
				Vector3 localPosition = target.localPosition;
				float num = (localPosition.x = x);
				Vector3 vector = (target.localPosition = localPosition);
			}
			else
			{
				float x2 = scaleMax / (1f / uiFilledSprite.fillAmount) + padding;
				Vector3 localScale = target.localScale;
				float num2 = (localScale.x = x2);
				Vector3 vector3 = (target.localScale = localScale);
			}
		}
	}

	public virtual void Main()
	{
	}
}
