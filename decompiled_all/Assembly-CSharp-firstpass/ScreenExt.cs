using UnityEngine;

public static class ScreenExt
{
	private static float dimHeight = 768f;

	public static float uiWidth => (float)Screen.width / ((float)Screen.height / uiHeight);

	public static float uiHeight => dimHeight;

	public static float width => (float)Screen.width / getDimK();

	public static float height => (float)Screen.height / getDimK();

	public static float getDimK()
	{
		return (float)Screen.width / uiWidth;
	}
}
