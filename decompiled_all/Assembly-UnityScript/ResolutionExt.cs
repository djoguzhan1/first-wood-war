using System;

[Serializable]
public class ResolutionExt
{
	public int width;

	public int height;

	public override string ToString()
	{
		return width + "x" + height;
	}
}
