using System;
using UnityEngine;

[AddComponentMenu("2D Toolkit/UI/tk2dUIScrollableArea")]
public class tk2dUIScrollableArea : MonoBehaviour
{
	public enum Axes
	{
		XAxis,
		YAxis
	}

	private const float SWIPE_SCROLLING_FIRST_SCROLL_THRESHOLD = 0.02f;

	private const float WITHOUT_SCROLLBAR_FIXED_SCROLL_WHEEL_PERCENT = 0.1f;

	[SerializeField]
	private float contentLength = 1f;

	[SerializeField]
	private float visibleAreaLength = 1f;

	public GameObject contentContainer;

	public tk2dUIScrollbar scrollBar;

	public tk2dUIItem backgroundUIItem;

	public Axes scrollAxes = Axes.YAxis;

	public bool allowSwipeScrolling = true;

	public bool allowScrollWheel = true;

	private bool isBackgroundButtonDown;

	private bool isBackgroundButtonOver;

	private Vector3 swipeScrollingPressDownStartLocalPos = Vector3.zero;

	private Vector3 swipeScrollingContentStartLocalPos = Vector3.zero;

	private Vector3 swipeScrollingContentDestLocalPos = Vector3.zero;

	private bool isSwipeScrollingInProgress;

	private Vector3 swipePrevScrollingContentPressLocalPos = Vector3.zero;

	private float swipeCurrVelocity;

	private float snapBackVelocity;

	private float percent;

	public float ContentLength
	{
		get
		{
			return contentLength;
		}
		set
		{
			ContentLengthVisibleAreaLengthChange(contentLength, value, visibleAreaLength, visibleAreaLength);
		}
	}

	public float VisibleAreaLength
	{
		get
		{
			return visibleAreaLength;
		}
		set
		{
			ContentLengthVisibleAreaLengthChange(contentLength, contentLength, visibleAreaLength, value);
		}
	}

	public float Value
	{
		get
		{
			return percent;
		}
		set
		{
			value = Mathf.Clamp(value, 0f, 1f);
			if (value != percent)
			{
				UnpressAllUIItemChildren();
			}
			percent = value;
			if (scrollBar != null)
			{
				scrollBar.SetScrollPercentWithoutEvent(percent);
			}
			SetContentPosition();
		}
	}

	private Vector3 ContentContainerOffset
	{
		get
		{
			return Vector3.Scale(new Vector3(-1f, 1f, 1f), contentContainer.transform.localPosition);
		}
		set
		{
			contentContainer.transform.localPosition = Vector3.Scale(new Vector3(-1f, 1f, 1f), value);
		}
	}

	public event Action<tk2dUIScrollableArea> OnScroll;

	private void OnEnable()
	{
		if (scrollBar != null)
		{
			scrollBar.OnScroll += ScrollBarMove;
		}
		if (backgroundUIItem != null)
		{
			backgroundUIItem.OnDown += BackgroundButtonDown;
			backgroundUIItem.OnRelease += BackgroundButtonRelease;
			backgroundUIItem.OnHoverOver += BackgroundButtonHoverOver;
			backgroundUIItem.OnHoverOut += BackgroundButtonHoverOut;
		}
	}

	private void OnDisable()
	{
		if (scrollBar != null)
		{
			scrollBar.OnScroll -= ScrollBarMove;
		}
		if (backgroundUIItem != null)
		{
			backgroundUIItem.OnDown -= BackgroundButtonDown;
			backgroundUIItem.OnRelease -= BackgroundButtonRelease;
			backgroundUIItem.OnHoverOver -= BackgroundButtonHoverOver;
			backgroundUIItem.OnHoverOut -= BackgroundButtonHoverOut;
		}
		if (isBackgroundButtonOver)
		{
			if (tk2dUIManager.Instance != null)
			{
				tk2dUIManager.Instance.OnScrollWheelChange -= BackgroundHoverOverScrollWheelChange;
			}
			isBackgroundButtonOver = false;
		}
		if (isBackgroundButtonDown)
		{
			if (tk2dUIManager.Instance != null)
			{
				tk2dUIManager.Instance.OnInputUpdate -= BackgroundOverUpdate;
			}
			isBackgroundButtonDown = false;
		}
		swipeCurrVelocity = 0f;
	}

	private void Start()
	{
		UpdateScrollbarActiveState();
	}

	private void BackgroundHoverOverScrollWheelChange(float mouseWheelChange)
	{
		if (mouseWheelChange > 0f)
		{
			if ((bool)scrollBar)
			{
				scrollBar.ScrollUpFixed();
			}
			else
			{
				Value -= 0.1f;
			}
		}
		else if (mouseWheelChange < 0f)
		{
			if ((bool)scrollBar)
			{
				scrollBar.ScrollDownFixed();
			}
			else
			{
				Value += 0.1f;
			}
		}
	}

	private void ScrollBarMove(tk2dUIScrollbar scrollBar)
	{
		Value = scrollBar.Value;
		isSwipeScrollingInProgress = false;
		if (isBackgroundButtonDown)
		{
			BackgroundButtonRelease();
		}
	}

	private void SetContentPosition()
	{
		Vector3 contentContainerOffset = ContentContainerOffset;
		float num = (contentLength - visibleAreaLength) * Value;
		if (num < 0f)
		{
			num = 0f;
		}
		if (scrollAxes == Axes.XAxis)
		{
			contentContainerOffset.x = num;
		}
		else if (scrollAxes == Axes.YAxis)
		{
			contentContainerOffset.y = num;
		}
		ContentContainerOffset = contentContainerOffset;
	}

	private void BackgroundButtonDown()
	{
		if (allowSwipeScrolling && contentLength > visibleAreaLength)
		{
			if (!isBackgroundButtonDown && !isSwipeScrollingInProgress)
			{
				tk2dUIManager.Instance.OnInputUpdate += BackgroundOverUpdate;
			}
			swipeScrollingPressDownStartLocalPos = base.transform.InverseTransformPoint(CalculateClickWorldPos(backgroundUIItem));
			swipePrevScrollingContentPressLocalPos = swipeScrollingPressDownStartLocalPos;
			swipeScrollingContentStartLocalPos = ContentContainerOffset;
			swipeScrollingContentDestLocalPos = swipeScrollingContentStartLocalPos;
			isBackgroundButtonDown = true;
			swipeCurrVelocity = 0f;
		}
	}

	private void BackgroundOverUpdate()
	{
		if (isBackgroundButtonDown)
		{
			UpdateSwipeScrollDestintationPosition();
		}
		if (!isSwipeScrollingInProgress)
		{
			return;
		}
		float num = 0f;
		if (scrollAxes == Axes.XAxis)
		{
			num = swipeScrollingContentDestLocalPos.x;
		}
		else if (scrollAxes == Axes.YAxis)
		{
			num = swipeScrollingContentDestLocalPos.y;
		}
		float num2 = 0f;
		float num3 = contentLength - visibleAreaLength;
		if (isBackgroundButtonDown)
		{
			if (num < num2)
			{
				num += (0f - num) / visibleAreaLength / 2f;
				if (num > num2)
				{
					num = num2;
				}
			}
			else if (num > num3)
			{
				num -= (num - num3) / visibleAreaLength / 2f;
				if (num < num3)
				{
					num = num3;
				}
			}
			if (scrollAxes == Axes.XAxis)
			{
				swipeScrollingContentDestLocalPos.x = num;
			}
			else if (scrollAxes == Axes.YAxis)
			{
				swipeScrollingContentDestLocalPos.y = num;
			}
			ContentContainerOffset = swipeScrollingContentDestLocalPos;
		}
		else
		{
			if (num < num2 || num > num3)
			{
				float target = ((!(num < num2)) ? num3 : num2);
				num = Mathf.SmoothDamp(num, target, ref snapBackVelocity, 0.05f, float.PositiveInfinity, tk2dUITime.deltaTime);
				swipeCurrVelocity = 0f;
			}
			else if (swipeCurrVelocity != 0f)
			{
				num += swipeCurrVelocity * tk2dUITime.deltaTime * 20f;
				if (swipeCurrVelocity > 0.1f || swipeCurrVelocity < 0.1f)
				{
					swipeCurrVelocity = Mathf.Lerp(swipeCurrVelocity, 0f, tk2dUITime.deltaTime * 2.5f);
				}
				else
				{
					swipeCurrVelocity = 0f;
				}
			}
			else
			{
				isSwipeScrollingInProgress = false;
				tk2dUIManager.Instance.OnInputUpdate -= BackgroundOverUpdate;
			}
			if (scrollAxes == Axes.XAxis)
			{
				swipeScrollingContentDestLocalPos.x = num;
			}
			else if (scrollAxes == Axes.YAxis)
			{
				swipeScrollingContentDestLocalPos.y = num;
			}
			ContentContainerOffset = swipeScrollingContentDestLocalPos;
		}
		if (scrollBar != null)
		{
			float scrollPercentWithoutEvent = percent;
			if (scrollAxes == Axes.XAxis)
			{
				scrollPercentWithoutEvent = ContentContainerOffset.x / (contentLength - visibleAreaLength);
			}
			else if (scrollAxes == Axes.YAxis)
			{
				scrollPercentWithoutEvent = ContentContainerOffset.y / (contentLength - visibleAreaLength);
			}
			scrollBar.SetScrollPercentWithoutEvent(scrollPercentWithoutEvent);
		}
	}

	private void UpdateSwipeScrollDestintationPosition()
	{
		Vector3 vector = base.transform.InverseTransformPoint(CalculateClickWorldPos(backgroundUIItem));
		Vector3 vector2 = vector - swipeScrollingPressDownStartLocalPos;
		vector2.x *= -1f;
		float f = 0f;
		if (scrollAxes == Axes.XAxis)
		{
			f = vector2.x;
			swipeCurrVelocity = 0f - (vector.x - swipePrevScrollingContentPressLocalPos.x);
		}
		else if (scrollAxes == Axes.YAxis)
		{
			f = vector2.y;
			swipeCurrVelocity = vector.y - swipePrevScrollingContentPressLocalPos.y;
		}
		if (!isSwipeScrollingInProgress && Mathf.Abs(f) > 0.02f)
		{
			isSwipeScrollingInProgress = true;
			tk2dUIManager.Instance.OverrideClearAllChildrenPresses(backgroundUIItem);
		}
		if (isSwipeScrollingInProgress)
		{
			Vector3 vector3 = swipeScrollingContentStartLocalPos + vector2;
			vector3.z = ContentContainerOffset.z;
			if (scrollAxes == Axes.XAxis)
			{
				vector3.y = ContentContainerOffset.y;
			}
			else if (scrollAxes == Axes.YAxis)
			{
				vector3.x = ContentContainerOffset.x;
			}
			vector3.z = ContentContainerOffset.z;
			swipeScrollingContentDestLocalPos = vector3;
			swipePrevScrollingContentPressLocalPos = vector;
		}
	}

	private void BackgroundButtonRelease()
	{
		if (allowSwipeScrolling)
		{
			if (isBackgroundButtonDown && !isSwipeScrollingInProgress)
			{
				tk2dUIManager.Instance.OnInputUpdate -= BackgroundOverUpdate;
			}
			isBackgroundButtonDown = false;
		}
	}

	private void BackgroundButtonHoverOver()
	{
		if (allowScrollWheel)
		{
			if (!isBackgroundButtonOver)
			{
				tk2dUIManager.Instance.OnScrollWheelChange += BackgroundHoverOverScrollWheelChange;
			}
			isBackgroundButtonOver = true;
		}
	}

	private void BackgroundButtonHoverOut()
	{
		if (isBackgroundButtonOver)
		{
			tk2dUIManager.Instance.OnScrollWheelChange -= BackgroundHoverOverScrollWheelChange;
		}
		isBackgroundButtonOver = false;
	}

	private Vector3 CalculateClickWorldPos(tk2dUIItem btn)
	{
		Vector2 position = btn.Touch.position;
		Vector3 result = tk2dUIManager.Instance.UICamera.ScreenToWorldPoint(new Vector3(position.x, position.y, btn.transform.position.z - tk2dUIManager.Instance.UICamera.transform.position.z));
		result.z = btn.transform.position.z;
		return result;
	}

	private void UpdateScrollbarActiveState()
	{
		bool flag = contentLength > visibleAreaLength;
		if (scrollBar != null && scrollBar.gameObject.activeSelf != flag)
		{
			tk2dUIBaseItemControl.ChangeGameObjectActiveState(scrollBar.gameObject, flag);
		}
	}

	private void ContentLengthVisibleAreaLengthChange(float prevContentLength, float newContentLength, float prevVisibleAreaLength, float newVisibleAreaLength)
	{
		float value = ((newContentLength - visibleAreaLength == 0f) ? 0f : ((prevContentLength - prevVisibleAreaLength) * Value / (newContentLength - newVisibleAreaLength)));
		contentLength = newContentLength;
		visibleAreaLength = newVisibleAreaLength;
		UpdateScrollbarActiveState();
		Value = value;
	}

	private void UnpressAllUIItemChildren()
	{
	}
}
