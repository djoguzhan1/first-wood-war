using System;
using UnityEngine;

[Serializable]
[ExecuteInEditMode]
public class UIRelativeScale : UIRelative
{
	private Transform tr;

	public virtual void Start()
	{
		tr = transform;
	}

	public override void UpdateHalf()
	{
		if (target != null)
		{
			Vector3 localScale = target.localScale;
			if (tr.localScale.x != localScale.x && change.x)
			{
				float x = localScale.x + padding.x;
				Vector3 localScale2 = tr.localScale;
				float num = (localScale2.x = x);
				Vector3 vector = (tr.localScale = localScale2);
			}
			if (tr.localScale.y != localScale.y && change.y)
			{
				float y = localScale.y + padding.y;
				Vector3 localScale3 = tr.localScale;
				float num2 = (localScale3.y = y);
				Vector3 vector3 = (tr.localScale = localScale3);
			}
			if (tr.localScale.z != localScale.z && change.z)
			{
				float z = localScale.z;
				Vector3 localScale4 = tr.localScale;
				float num3 = (localScale4.z = z);
				Vector3 vector5 = (tr.localScale = localScale4);
			}
		}
	}

	public virtual void Main()
	{
	}
}
