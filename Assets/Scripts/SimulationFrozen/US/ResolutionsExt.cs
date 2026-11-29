using System;
using UnityEngine;

[Serializable]
public class ResolutionsExt
{
	[NonSerialized]
	public static int minWidth = 900;

	public static int GetHeight(int thisWidth, int width, int height)
	{
		return Mathf.RoundToInt(height * thisWidth / width);
	}
}
