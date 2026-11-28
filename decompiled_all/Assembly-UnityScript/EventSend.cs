using System;
using System.Collections.Generic;
using UnityEngine;

[Serializable]
public class EventSend : MonoBehaviourExt
{
	[NonSerialized]
	private static EventSend _eventSend;

	public EventSendMessage[] list;

	public List<EventSendMessage> _list;

	public bool raycastAll;

	private Ray ray;

	private LayerMask mask;

	private RaycastHit tempHit;

	private bool tempHitPointValue;

	private Vector3 tempHitPoint;

	private bool dragMove;

	private Vector2 dragStart;

	public virtual void Awake()
	{
		if (!(_eventSend != null))
		{
			_eventSend = this;
		}
	}

	public static void addElement(EventSendMessage evt)
	{
		_eventSend._list.Add(evt);
		_eventSend.list = _eventSend._list.ToArray();
	}

	public static void removeElement(EventSendMessage evt)
	{
		_eventSend._list.Remove(evt);
		_eventSend.list = _eventSend._list.ToArray();
	}

	public virtual void OnEnable()
	{
		FingerGestures.OnDragBegin += OnDragBegin;
		FingerGestures.OnDragMove += OnDragMove;
		FingerGestures.OnDragEnd += OnDragEnd;
		FingerGestures.OnFingerUp += OnFingerUp;
		FingerGestures.OnFingerDown += OnFingerDown;
		FingerGestures.OnFingerTap += OnFingerTap;
		FingerGestures.OnFingerMoveBegin += OnFingerMoveBegin;
		FingerGestures.OnFingerMove += OnFingerMove;
		FingerGestures.OnFingerMoveEnd += OnFingerMoveEnd;
	}

	public virtual void OnDisable()
	{
		FingerGestures.OnDragBegin -= OnDragBegin;
		FingerGestures.OnDragMove -= OnDragMove;
		FingerGestures.OnDragEnd -= OnDragEnd;
		FingerGestures.OnFingerUp -= OnFingerUp;
		FingerGestures.OnFingerDown -= OnFingerDown;
		FingerGestures.OnFingerTap -= OnFingerTap;
		FingerGestures.OnFingerMoveBegin -= OnFingerMoveBegin;
		FingerGestures.OnFingerMove -= OnFingerMove;
		FingerGestures.OnFingerMoveEnd -= OnFingerMoveEnd;
	}

	public virtual void OnFingerMoveBegin(int fingerIndex, Vector2 fingerPos)
	{
		getRay(fingerPos);
		int i = 0;
		EventSendMessage[] array = list;
		for (int length = array.Length; i < length; i++)
		{
			if ((bool)array[i] && array[i].type == EventSendMessageType.Once && array[i].phase == EventSendMessagePhase.Began)
			{
				RaycastHit hit = tempHit;
				if (array[i].accordingOnMask)
				{
					hit = getRay(fingerPos, array[i].mask);
				}
				if (checkForHit(array[i].gameObject, hit))
				{
					array[i].call(tempHit.point);
				}
			}
		}
	}

	public virtual void OnFingerMove(int fingerIndex, Vector2 fingerPos)
	{
		getRay(fingerPos);
		int i = 0;
		EventSendMessage[] array = list;
		for (int length = array.Length; i < length; i++)
		{
			if ((bool)array[i] && array[i].type == EventSendMessageType.Once && (array[i].phase == EventSendMessagePhase.Moved || array[i].phase == EventSendMessagePhase.Stationary))
			{
				RaycastHit hit = tempHit;
				if (array[i].accordingOnMask)
				{
					hit = getRay(fingerPos, array[i].mask);
				}
				if (checkForHit(array[i].gameObject, hit))
				{
					array[i].call(tempHit.point);
				}
			}
		}
	}

	public virtual void OnFingerMoveEnd(int fingerIndex, Vector2 fingerPos)
	{
		getRay(fingerPos);
		int i = 0;
		EventSendMessage[] array = list;
		for (int length = array.Length; i < length; i++)
		{
			if ((bool)array[i] && array[i].type == EventSendMessageType.Once && (array[i].phase == EventSendMessagePhase.Ended || array[i].phase == EventSendMessagePhase.Canceled))
			{
				RaycastHit hit = tempHit;
				if (array[i].accordingOnMask)
				{
					hit = getRay(fingerPos, array[i].mask);
				}
				if (checkForHit(array[i].gameObject, hit))
				{
					array[i].call(tempHit.point);
				}
			}
		}
	}

	public virtual void OnDragEnd(Vector2 fingerPos)
	{
		getRay(fingerPos);
		int i = 0;
		EventSendMessage[] array = list;
		for (int length = array.Length; i < length; i++)
		{
			if ((bool)array[i] && array[i].type == EventSendMessageType.Drag && array[i].firstChecked)
			{
				array[i].firstChecked = false;
				array[i].hitSecond = tempHit;
				array[i].call(tempHit.point);
				App.playCamera();
			}
		}
	}

	public virtual void OnDragMove(Vector2 fingerPos, Vector2 delta)
	{
		if (!(Vector2.Distance(dragStart, fingerPos) <= 15f) && !(Tutorial.instance != null))
		{
			Players.OnDragMove();
			dragMove = true;
		}
	}

	public virtual void OnDragBegin(Vector2 fingerPos, Vector2 startPos)
	{
		dragStart = startPos;
		dragMove = false;
		getRay(fingerPos);
		int i = 0;
		EventSendMessage[] array = list;
		for (int length = array.Length; i < length; i++)
		{
			if ((bool)array[i] && array[i].type == EventSendMessageType.Drag)
			{
				RaycastHit hit = tempHit;
				if (array[i].accordingOnMask)
				{
					hit = getRay(fingerPos, array[i].mask);
				}
				if (checkForHit(array[i].gameObject, hit))
				{
					App.pauseCamera();
					array[i].firstChecked = true;
					array[i].hitFirst = tempHit;
				}
			}
		}
	}

	public virtual void OnFingerUp(int fingerIndex, Vector2 fingerPos, float delta)
	{
		if (dragMove)
		{
			return;
		}
		getRay(fingerPos);
		int i = 0;
		EventSendMessage[] array = list;
		for (int length = array.Length; i < length; i++)
		{
			if (!array[i] || array[i].type != EventSendMessageType.Once || (array[i].phase != EventSendMessagePhase.OnFingerUp && array[i].phase != EventSendMessagePhase.Ended))
			{
				continue;
			}
			tempHitPointValue = false;
			RaycastHit hit = tempHit;
			if (array[i].accordingOnMask)
			{
				hit = getRay(fingerPos, array[i].mask);
			}
			if ((!array[i].mustBeCurrentObject && tempHitPointValue) || (array[i].mustBeCurrentObject && checkForHit(array[i].gameObject, hit)))
			{
				if (tempHitPointValue)
				{
					array[i].call(tempHitPoint);
				}
				else
				{
					array[i].call(tempHit.point);
				}
			}
		}
	}

	public virtual void OnFingerDown(int fingerIndex, Vector2 fingerPos)
	{
		dragMove = false;
		getRay(fingerPos);
		int i = 0;
		EventSendMessage[] array = list;
		for (int length = array.Length; i < length; i++)
		{
			if ((bool)array[i] && array[i].type == EventSendMessageType.Once && (array[i].phase == EventSendMessagePhase.OnFingerDown || array[i].phase == EventSendMessagePhase.Began))
			{
				RaycastHit hit = tempHit;
				if (array[i].accordingOnMask)
				{
					hit = getRay(fingerPos, array[i].mask);
				}
				if (checkForHit(array[i].gameObject, hit))
				{
					array[i].call(tempHit.point);
				}
			}
		}
	}

	public virtual void OnFingerTap(int fingerIndex, Vector2 fingerPos, int tapCount)
	{
		getRay(fingerPos);
		int i = 0;
		EventSendMessage[] array = list;
		for (int length = array.Length; i < length; i++)
		{
			if ((bool)array[i] && array[i].type == EventSendMessageType.Once && array[i].phase == EventSendMessagePhase.OnTap)
			{
				RaycastHit hit = tempHit;
				if (array[i].accordingOnMask)
				{
					hit = getRay(fingerPos, array[i].mask);
				}
				if (checkForHit(array[i].gameObject, hit))
				{
					array[i].call(tempHit.point);
				}
			}
		}
	}

	private RaycastHit getRay(Vector2 startPos, LayerMask mask)
	{
		RaycastHit hitInfo = tempHit;
		tempHitPointValue = false;
		RaycastHit result;
		if (App.uiCamera != null)
		{
			ray = App.uiCamera.ScreenPointToRay(startPos);
			if (Physics.Raycast(ray, out hitInfo, 1000f))
			{
				result = hitInfo;
				goto IL_00e7;
			}
		}
		if (App.mainCamera != null)
		{
			ray = App.mainCamera.ScreenPointToRay(startPos);
			if (Physics.Raycast(ray, out hitInfo, 1000f, mask) && hitInfo.transform != null && (mask.value & (1 << hitInfo.transform.gameObject.layer)) != 0)
			{
				tempHitPointValue = true;
				tempHitPoint = hitInfo.point;
				result = hitInfo;
				goto IL_00e7;
			}
		}
		result = hitInfo;
		goto IL_00e7;
		IL_00e7:
		return result;
	}

	private void getRay(Vector2 startPos)
	{
		RaycastHit hitInfo = default(RaycastHit);
		tempHitPointValue = false;
		if ((bool)App.uiCamera)
		{
			ray = App.uiCamera.ScreenPointToRay(startPos);
			mask = App.uiCamera.cullingMask;
			if (Physics.Raycast(ray, out hitInfo, 1000f, mask))
			{
				tempHit = hitInfo;
				return;
			}
		}
		if ((bool)App.mainCamera)
		{
			ray = App.mainCamera.ScreenPointToRay(startPos);
			mask = App.mainCamera.cullingMask;
			if (Physics.Raycast(ray, out hitInfo, 1000f, mask))
			{
				tempHit = hitInfo;
				return;
			}
		}
		if ((bool)Camera.main)
		{
			ray = Camera.main.ScreenPointToRay(startPos);
			mask = Camera.main.cullingMask;
			if (Physics.Raycast(ray, out hitInfo, 1000f, mask))
			{
				tempHit = hitInfo;
			}
		}
	}

	private bool checkForHit(GameObject go, RaycastHit hit)
	{
		return (hit.transform != null && go == hit.transform.gameObject) ? true : false;
	}

	public virtual void OnDrawGizmos()
	{
		Gizmos.DrawRay(ray);
	}
}
