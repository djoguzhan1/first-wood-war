using System;
using UnityEngine;

[Serializable]
[ExecuteInEditMode]
public class UIInnerDrag : MonoBehaviourExt
{
	private UIInner uiInner;

	public virtual void Awake()
	{
		if (!uiInner)
		{
			uiInner = Misc.FindInParents(typeof(UIInner), gameObject) as UIInner;
		}
	}

	public virtual void OnEnable()
	{
		FingerGestures.OnDragBegin += OnDragBegin;
		FingerGestures.OnDragMove += OnDragMove;
		FingerGestures.OnDragEnd += OnDragEnd;
	}

	public virtual void OnDisable()
	{
		FingerGestures.OnDragBegin -= OnDragBegin;
		FingerGestures.OnDragMove -= OnDragMove;
		FingerGestures.OnDragEnd -= OnDragEnd;
	}

	public virtual void OnDragBegin(Vector2 fingerPos, Vector2 startPos)
	{
		if (PlayerPrefsExt.GetInt("Level1Completed") != 0 && !(UIButtonMessage.tutorialWaitForClickOn != null) && (bool)uiInner)
		{
			uiInner.OnDragBegin(fingerPos, startPos);
		}
	}

	public virtual void OnDragMove(Vector2 fingerPos, Vector2 delta)
	{
		if (PlayerPrefsExt.GetInt("Level1Completed") != 0 && !(UIButtonMessage.tutorialWaitForClickOn != null) && (bool)uiInner)
		{
			uiInner.OnDragMove(fingerPos, delta);
		}
	}

	public virtual void OnDragEnd(Vector2 fingerPos)
	{
		if (PlayerPrefsExt.GetInt("Level1Completed") != 0 && !(UIButtonMessage.tutorialWaitForClickOn != null) && (bool)uiInner)
		{
			uiInner.OnDragEnd(fingerPos);
		}
	}

	public virtual void Main()
	{
	}
}
