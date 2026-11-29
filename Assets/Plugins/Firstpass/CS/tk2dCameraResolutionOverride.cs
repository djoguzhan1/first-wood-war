using System;
using UnityEngine;

[Serializable]
public class tk2dCameraResolutionOverride
{
	public enum AutoScaleMode
	{
		None,
		FitWidth,
		FitHeight,
		FitVisible,
		StretchToFit,
		PixelPerfectFit
	}

	public enum FitMode
	{
		Constant,
		Center
	}

	public string name;

	public int width;

	public int height;

	public float scale = 1f;

	public Vector2 offsetPixels = new Vector2(0f, 0f);

	public AutoScaleMode autoScaleMode;

	public FitMode fitMode;

	public bool Match(int pixelWidth, int pixelHeight)
	{
		return (width == -1 || pixelWidth == width) && (height == -1 || pixelHeight == height);
	}
}
