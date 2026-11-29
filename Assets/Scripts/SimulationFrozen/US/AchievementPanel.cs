using System;
using System.Collections;
using System.Collections.Generic;
using Boo.Lang.Runtime;
using UnityEngine;
using UnityScript.Lang;

[Serializable]
public class AchievementPanel : MonoBehaviourExt
{
	[Serializable]
	public enum showType
	{
		All,
		Recommended,
		Completed,
		LevelNonCompleted,
		LevelCompleted
	}

	public showType show;

	public Window window;

	public bool hideWindowIfEmpty;

	public bool recommendedActive;

	public int recommendedCount;

	public float recommendedChangeTime;

	public GameObject infoNoItems;

	public UIDraggablePanel uiDraggablePanel;

	private float recommendedChangeTimeCurrent;

	private List<UITable> uiTables;

	public UITable uiTable;

	private Transform transformParent;

	private int tableIndex;

	public AchievementPanel()
	{
		recommendedActive = true;
		recommendedCount = 4;
		recommendedChangeTime = 2f;
	}

	public virtual void setActive()
	{
		recommendedActive = true;
	}

	public virtual void setInactive()
	{
		recommendedActive = false;
	}

	public virtual void Start()
	{
		refresh();
	}

	public virtual void OnRefresh()
	{
		if (show == showType.Recommended)
		{
			refresh();
		}
	}

	public virtual void Update()
	{
		if (show == showType.Recommended && recommendedChangeTime != 0f && recommendedActive)
		{
			recommendedChangeTimeCurrent += Time.deltaTime;
			if (!(recommendedChangeTimeCurrent <= recommendedChangeTime))
			{
				recommendedChangeTimeCurrent = 0f;
				refresh();
			}
		}
	}

	private void refresh()
	{
		transformParent = transform;
		bool all = false;
		if (show == showType.All)
		{
			uiTables = new List<UITable>();
			uiTable.columns = 1;
			all = true;
		}
		AchievementItem achievementItem = null;
		string[] keys = Achievements.getKeys(all);
		UIWidget uIWidget = null;
		IEnumerator enumerator = GetComponentsInChildren(typeof(AchievementItem)).GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is AchievementItem))
			{
				obj = RuntimeServices.Coerce(obj, typeof(AchievementItem));
			}
			achievementItem = (AchievementItem)obj;
			UnityEngine.Object.DestroyImmediate(achievementItem.gameObject);
		}
		int num = 0;
		int num2 = 0;
		string text = null;
		IEnumerator enumerator2 = keys.GetEnumerator();
		while (enumerator2.MoveNext())
		{
			object obj2 = enumerator2.Current;
			if (!(obj2 is string))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(string));
			}
			text = (string)obj2;
			if (Achievements.isRecommended(1, text) && show == showType.Recommended)
			{
				num2++;
			}
		}
		string[] array = new string[num2];
		num = 0;
		bool flag = false;
		IEnumerator enumerator3 = keys.GetEnumerator();
		while (enumerator3.MoveNext())
		{
			object obj3 = enumerator3.Current;
			if (!(obj3 is string))
			{
				obj3 = RuntimeServices.Coerce(obj3, typeof(string));
			}
			text = (string)obj3;
			flag = false;
			if (Achievements.isCompleted(1, text))
			{
				flag = true;
			}
			switch (show)
			{
			case showType.Recommended:
				if (Achievements.isRecommended(1, text))
				{
					array.SetValue(text, num);
					num++;
				}
				break;
			case showType.LevelNonCompleted:
				if (!Achievements.isCompleted(1, text) && Achievements.isLevelMap(1, PlayerPrefsExt.GetInt("LastLevel", 0), text))
				{
					num = insertItem(num, text, enable: true);
				}
				break;
			case showType.LevelCompleted:
				if (Achievements.isLevelMap(1, PlayerPrefsExt.GetInt("LastLevel", 0), text))
				{
					num = insertItem(num, text, flag);
				}
				break;
			case showType.Completed:
				if (Achievements.isCompleted(1, text))
				{
					num = insertItem(num, text, flag);
				}
				break;
			case showType.All:
				num = insertItem(num, text, showAll: true, flag);
				break;
			}
		}
		if (show == showType.Recommended)
		{
			Misc.randomizeArray(array);
			num = 0;
			IEnumerator enumerator4 = array.GetEnumerator();
			while (enumerator4.MoveNext())
			{
				object obj4 = enumerator4.Current;
				if (!(obj4 is string))
				{
					obj4 = RuntimeServices.Coerce(obj4, typeof(string));
				}
				text = (string)obj4;
				if (!Achievements.isCompleted(1, text))
				{
					num = insertItem(num, text, enable: true);
					if (num >= recommendedCount)
					{
						break;
					}
				}
			}
		}
		if (num == 0)
		{
			if ((bool)infoNoItems)
			{
				IEnumerator enumerator5 = infoNoItems.GetComponentsInChildren(typeof(UIWidget)).GetEnumerator();
				while (enumerator5.MoveNext())
				{
					object obj5 = enumerator5.Current;
					if (!(obj5 is UIWidget))
					{
						obj5 = RuntimeServices.Coerce(obj5, typeof(UIWidget));
					}
					uIWidget = (UIWidget)obj5;
					uIWidget.enabled = true;
				}
			}
			if (hideWindowIfEmpty)
			{
				window.hideAll();
			}
		}
		else if ((bool)infoNoItems)
		{
			IEnumerator enumerator6 = infoNoItems.GetComponentsInChildren(typeof(UIWidget)).GetEnumerator();
			while (enumerator6.MoveNext())
			{
				object obj6 = enumerator6.Current;
				if (!(obj6 is UIWidget))
				{
					obj6 = RuntimeServices.Coerce(obj6, typeof(UIWidget));
				}
				uIWidget = (UIWidget)obj6;
				uIWidget.enabled = false;
			}
		}
		IEnumerator enumerator7 = UnityRuntimeServices.GetEnumerator(uiTables);
		while (enumerator7.MoveNext())
		{
			object obj7 = enumerator7.Current;
			if (!(obj7 is UITable))
			{
				obj7 = RuntimeServices.Coerce(obj7, typeof(UITable));
			}
			UITable uITable = (UITable)obj7;
			if ((bool)uITable)
			{
				uITable.Start();
				UnityRuntimeServices.Update(enumerator7, uITable);
			}
		}
		uiTable.Start();
		refreshCollider();
	}

	private void refreshCollider()
	{
		if ((bool)uiDraggablePanel)
		{
			uiDraggablePanel.repositionClipping = true;
		}
		NGUITools.AddWidgetCollider(gameObject);
	}

	private int insertItem(int i, string key, bool enable)
	{
		return insertItem(i, key, showAll: false, enable);
	}

	private int insertItem(int i, string key, bool showAll, bool enable)
	{
		GameObject gameObject = null;
		AchievementItem achievementItem = null;
		bool flag = AchievementsConfig.isSeparator(key);
		bool flag2 = AchievementsConfig.isHeader(key);
		string rhs = string.Empty;
		string rhs2 = string.Empty;
		i++;
		if (flag2)
		{
			transformParent = transform;
			while ((i - 1) % uiTable.columns != 0)
			{
				gameObject = new GameObject("Item" + i.ToString("000") + "-System.Null");
				gameObject.transform.parent = transform;
				i++;
			}
			rhs = "-System.Header";
			rhs2 = "Header";
		}
		if (show == showType.LevelCompleted || show == showType.LevelNonCompleted)
		{
			rhs2 = "Big";
		}
		gameObject = ((GameObject)UnityEngine.Object.Instantiate(Resources.Load("Prefabs/UI/AchievementItem" + rhs2) as GameObject)) as GameObject;
		gameObject.transform.parent = transformParent;
		gameObject.transform.localPosition = Vector3.zero;
		gameObject.transform.localRotation = Quaternion.identity;
		gameObject.transform.localScale = Vector3.one;
		gameObject.name = "Item" + i.ToString("000") + rhs;
		achievementItem = ((AchievementItem)gameObject.GetComponent(typeof(AchievementItem))) as AchievementItem;
		if (!enable && !flag2)
		{
			int j = 0;
			Component[] componentsInChildren = gameObject.GetComponentsInChildren(typeof(UIWidget), includeInactive: true);
			for (int length = componentsInChildren.Length; j < length; j++)
			{
				float a = 0.5f;
				Color color = ((UIWidget)componentsInChildren[j]).color;
				float num = (color.a = a);
				Color color2 = (((UIWidget)componentsInChildren[j]).color = color);
			}
		}
		if (flag2)
		{
			if (flag)
			{
				gameObject.transform.Find("Back").gameObject.SetActive(value: true);
				gameObject.transform.Find("Empty").gameObject.SetActive(value: true);
			}
			else
			{
				gameObject.transform.Find("Back").gameObject.SetActive(value: false);
				gameObject.transform.Find("Empty").gameObject.SetActive(value: false);
			}
			achievementItem.key = key;
			achievementItem.title = AchievementsConfig.getTitle(key);
		}
		else
		{
			achievementItem.key = key;
			achievementItem.title = AchievementsConfig.getTitle(key);
			achievementItem.text = AchievementsConfig.getDescription(key);
			achievementItem.icon = AchievementsConfig.getIcon(key);
		}
		if (flag2)
		{
			tableIndex++;
			gameObject = ((GameObject)UnityEngine.Object.Instantiate(Resources.Load("Prefabs/UI/AchievementTable") as GameObject)) as GameObject;
			gameObject.transform.parent = transform;
			gameObject.transform.localPosition = Vector3.zero;
			gameObject.transform.localRotation = Quaternion.identity;
			gameObject.transform.localScale = Vector3.one;
			gameObject.name = "Item" + i.ToString("000") + "-Table" + tableIndex;
			transformParent = gameObject.transform;
			uiTables.Add(((UITable)gameObject.GetComponent(typeof(UITable))) as UITable);
		}
		if (flag2)
		{
			while (i % uiTable.columns != 0)
			{
				gameObject = new GameObject("Item" + i.ToString("000") + ".System.Null");
				gameObject.transform.parent = transform;
				i++;
			}
		}
		achievementItem = null;
		gameObject = null;
		return i;
	}
}
