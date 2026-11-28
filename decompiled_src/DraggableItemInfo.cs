using System;
using UnityEngine;

[Serializable]
public class DraggableItemInfo
{
	public Vector3 startPosition;

	public Vector3 currentPosition;

	public Vector2 startPointPosition;

	public Vector2 currentPointPosition;

	public EventSendMessagePhase phase;
}
