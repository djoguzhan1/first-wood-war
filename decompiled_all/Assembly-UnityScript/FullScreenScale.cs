using System;
using UnityEngine;

[Serializable]
public class FullScreenScale : MonoBehaviourExt
{
	public bool square;

	public Vector2Boolean scale;

	private float oldX;

	private float oldY;

	public virtual void Setup()
	{
		if (scale.x)
		{
			float width = ScreenExt.width;
			Vector3 localScale = transform.localScale;
			float num = (localScale.x = width);
			Vector3 vector = (transform.localScale = localScale);
			if (square)
			{
				float width2 = ScreenExt.width;
				Vector3 localScale2 = transform.localScale;
				float num2 = (localScale2.y = width2);
				Vector3 vector3 = (transform.localScale = localScale2);
			}
		}
		if (scale.y)
		{
			float height = ScreenExt.height;
			Vector3 localScale3 = transform.localScale;
			float num3 = (localScale3.y = height);
			Vector3 vector5 = (transform.localScale = localScale3);
			if (square)
			{
				float height2 = ScreenExt.height;
				Vector3 localScale4 = transform.localScale;
				float num4 = (localScale4.x = height2);
				Vector3 vector7 = (transform.localScale = localScale4);
			}
		}
	}

	public virtual void Update()
	{
		if (oldX != (float)Screen.width || oldY != (float)Screen.height)
		{
			oldX = Screen.width;
			oldY = Screen.height;
			Setup();
		}
	}
}
