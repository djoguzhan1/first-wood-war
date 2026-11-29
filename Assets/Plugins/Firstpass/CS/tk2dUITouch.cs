using UnityEngine;

public struct tk2dUITouch
{
	public const int MOUSE_POINTER_FINGER_ID = 9999;

	public TouchPhase phase { get; private set; }

	public int fingerId { get; private set; }

	public Vector2 position { get; private set; }

	public Vector2 deltaPosition { get; private set; }

	public float deltaTime { get; private set; }

	public tk2dUITouch(TouchPhase phase, int fingerID, Vector2 position, Vector2 deltaPosition, float deltaTime) : this()
	{
		this.phase = phase;
		fingerId = fingerID;
		this.position = position;
		this.deltaPosition = deltaPosition;
		this.deltaTime = deltaTime;
	}

	public tk2dUITouch(Touch touch) : this()
	{
		phase = touch.phase;
		fingerId = touch.fingerId;
		position = touch.position;
		deltaPosition = touch.deltaPosition;
		deltaTime = touch.deltaTime;
	}

	public override string ToString()
	{
		return string.Concat(phase.ToString(), ",", fingerId, ",", position, ",", deltaPosition, ",", deltaTime);
	}
}
