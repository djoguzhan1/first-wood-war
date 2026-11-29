using System;
using UnityEngine;

[Serializable]
public class DraggableItem : MonoBehaviourExt
{
	public DraggableItemInfo dragInfo;

	public virtual void OnDragStart()
	{
		dragInfo.phase = EventSendMessagePhase.Began;
		dragInfo.startPosition = transform.position;
		if (Input.touchCount > 0)
		{
			dragInfo.startPointPosition = Input.touches[0].position;
		}
		else
		{
			dragInfo.startPointPosition = Input.mousePosition;
		}
	}

	public virtual void OnDragMove()
	{
		dragInfo.phase = EventSendMessagePhase.Moved;
		dragInfo.currentPosition = transform.position;
		if (Input.touchCount > 0)
		{
			dragInfo.currentPointPosition = Input.touches[0].position;
		}
		else
		{
			dragInfo.currentPointPosition = Input.mousePosition;
		}
		updateVisual();
	}

	public virtual void OnDragEnd()
	{
		dragInfo.phase = EventSendMessagePhase.Ended;
	}

	private void updateVisual()
	{
		dragInfo.currentPosition = dragInfo.startPosition + (Vector3)(dragInfo.startPointPosition - dragInfo.currentPointPosition);
		transform.position = dragInfo.currentPosition;
	}
}
