using System;

[Serializable]
public class tk2dSpriteCollectionSize
{
	public enum Type
	{
		Explicit,
		Tk2dCamera
	}

	public Type type;

	public float orthoSize = 10f;

	public float width = 960f;

	public float height = 640f;

	public float OrthoSize => type switch
	{
		Type.Explicit => orthoSize, 
		Type.Tk2dCamera => 0.5f, 
		_ => orthoSize, 
	};

	public float TargetHeight => type switch
	{
		Type.Explicit => height, 
		Type.Tk2dCamera => 1f, 
		_ => height, 
	};

	public static tk2dSpriteCollectionSize Explicit(float orthoSize, float targetHeight)
	{
		return ForResolution(orthoSize, targetHeight, targetHeight);
	}

	public static tk2dSpriteCollectionSize ForResolution(float orthoSize, float width, float height)
	{
		tk2dSpriteCollectionSize tk2dSpriteCollectionSize2 = new tk2dSpriteCollectionSize();
		tk2dSpriteCollectionSize2.type = Type.Explicit;
		tk2dSpriteCollectionSize2.orthoSize = orthoSize;
		tk2dSpriteCollectionSize2.width = width;
		tk2dSpriteCollectionSize2.height = height;
		return tk2dSpriteCollectionSize2;
	}

	public static tk2dSpriteCollectionSize ForTk2dCamera()
	{
		tk2dSpriteCollectionSize tk2dSpriteCollectionSize2 = new tk2dSpriteCollectionSize();
		tk2dSpriteCollectionSize2.type = Type.Tk2dCamera;
		return tk2dSpriteCollectionSize2;
	}

	public void CopyFrom(tk2dSpriteCollectionSize source)
	{
		type = source.type;
		width = source.width;
		height = source.height;
		orthoSize = source.orthoSize;
	}
}
