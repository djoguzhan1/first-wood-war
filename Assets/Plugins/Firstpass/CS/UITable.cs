using System.Collections.Generic;
using UnityEngine;

[ExecuteInEditMode]
[AddComponentMenu("NGUI/Interaction/Table")]
public class UITable : MonoBehaviour
{
	public enum Direction
	{
		Down,
		Up,
		RightDown,
		RightUp,
		LeftDown,
		LeftUp
	}

	public delegate void OnReposition();

	public int columns;

	public Direction direction;

	public Vector2 padding = Vector2.zero;

	public bool sorted;

	public bool reverse;

	public bool hideIgnored;

	public bool hideInactive = true;

	public bool repositionNow;

	public bool keepWithinPanel;

	public OnReposition onReposition;

	private UIPanel mPanel;

	private UIDraggablePanel mDrag;

	private bool mStarted;

	public static int SortByName(Transform a, Transform b)
	{
		return string.Compare(a.name, b.name);
	}

	public static int SortByNameReverse(Transform b, Transform a)
	{
		return string.Compare(a.name, b.name);
	}

	private void RepositionVariableSize(List<Transform> children)
	{
		float num = 0f;
		float num2 = 0f;
		int num3 = ((columns <= 0) ? 1 : (children.Count / columns + 1));
		int num4 = ((columns <= 0) ? children.Count : columns);
		Bounds[,] array = new Bounds[num3, num4];
		Bounds[] array2 = new Bounds[num4];
		Bounds[] array3 = new Bounds[num3];
		int num5 = 0;
		int num6 = 0;
		int i = 0;
		for (int count = children.Count; i < count; i++)
		{
			Transform transform = children[i];
			Bounds bounds = NGUIMath.CalculateRelativeWidgetBounds(transform);
			Vector3 localScale = transform.localScale;
			bounds.min = Vector3.Scale(bounds.min, localScale);
			bounds.max = Vector3.Scale(bounds.max, localScale);
			array[num6, num5] = bounds;
			array2[num5].Encapsulate(bounds);
			array3[num6].Encapsulate(bounds);
			if (++num5 >= columns && columns > 0)
			{
				num5 = 0;
				num6++;
			}
		}
		num5 = 0;
		num6 = 0;
		int j = 0;
		for (int count2 = children.Count; j < count2; j++)
		{
			Transform transform2 = children[j];
			Bounds bounds2 = array[num6, num5];
			Bounds bounds3 = array2[num5];
			Bounds bounds4 = array3[num6];
			Vector3 localPosition = transform2.localPosition;
			if (direction == Direction.Down || direction == Direction.RightDown || direction == Direction.LeftDown)
			{
				localPosition.x = num + bounds2.extents.x - bounds2.center.x;
				localPosition.y = 0f - num2 - bounds2.extents.y - bounds2.center.y;
				float num7 = (bounds2.max.y - bounds2.min.y - bounds4.max.y + bounds4.min.y) * 0.5f - padding.y;
				if (direction == Direction.LeftDown)
				{
					localPosition.y -= num7;
					localPosition.x = 0f - num - bounds2.extents.x - bounds2.center.x;
					localPosition.x -= bounds2.min.x - bounds3.min.x + padding.x;
				}
				else
				{
					if (direction == Direction.Down)
					{
						localPosition.y += num7;
					}
					localPosition.x += bounds2.min.x - bounds3.min.x + padding.x;
				}
			}
			else if (direction == Direction.Up || direction == Direction.RightUp || direction == Direction.LeftUp)
			{
				localPosition.x = num + bounds2.extents.x - bounds2.center.x;
				localPosition.y = num2 + bounds2.extents.y - bounds2.center.y;
				float num7 = (bounds2.max.y - bounds2.min.y - bounds4.max.y + bounds4.min.y) * 0.5f - padding.y;
				if (direction == Direction.LeftUp)
				{
					localPosition.y -= num7;
					localPosition.x = 0f - num - bounds2.extents.x - bounds2.center.x;
					localPosition.x -= bounds2.min.x - bounds3.min.x + padding.x;
				}
				else
				{
					if (direction == Direction.Up)
					{
						localPosition.y += num7;
					}
					localPosition.x += bounds2.min.x - bounds3.min.x + padding.x;
				}
			}
			num += bounds3.max.x - bounds3.min.x + padding.x * 2f;
			transform2.localPosition = localPosition;
			if (++num5 >= columns && columns > 0)
			{
				num5 = 0;
				num6++;
				num = 0f;
				num2 += bounds4.size.y + padding.y * 2f;
			}
		}
	}

	public void Reposition()
	{
		if (mStarted)
		{
			Transform transform = base.transform;
			List<Transform> list = new List<Transform>();
			for (int i = 0; i < transform.childCount; i++)
			{
				Transform child = transform.GetChild(i);
				if ((bool)child && (!hideInactive || child.gameObject.active) && (!hideIgnored || child.GetComponent<StorageBoolean>().value))
				{
					list.Add(child);
				}
			}
			if (reverse)
			{
				list.Sort(SortByNameReverse);
			}
			else if (sorted)
			{
				list.Sort(SortByName);
			}
			if (list.Count > 0)
			{
				RepositionVariableSize(list);
			}
			if (mPanel != null && mDrag == null && keepWithinPanel)
			{
				mPanel.ConstrainTargetToBounds(transform, immediate: true);
			}
			if (mDrag != null)
			{
				mDrag.UpdateScrollbars(recalculateBounds: true);
			}
		}
		else
		{
			repositionNow = true;
		}
	}

	public void Start()
	{
		mStarted = true;
		if (keepWithinPanel && !Application.isPlaying)
		{
			mPanel = NGUITools.FindInParents<UIPanel>(base.gameObject);
			mDrag = NGUITools.FindInParents<UIDraggablePanel>(base.gameObject);
		}
		Reposition();
		repositionNow = true;
	}

	private void LateUpdate()
	{
		if (repositionNow)
		{
			repositionNow = false;
			Reposition();
			if (onReposition != null)
			{
				onReposition();
			}
		}
	}
}
