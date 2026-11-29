using System;
using System.Collections;
using System.Collections.Generic;
using UnityEngine;

[ExecuteInEditMode]
public class UnitsPull : MonoBehaviourExt
{
	[Serializable]
	public class UnitsPullItem
	{
		[Serializable]
		public class GameObjectItem
		{
			private bool _active;

			public GameObject gameObject;

			public bool active
			{
				get
				{
					return _active;
				}
				set
				{
					_active = value;
					if (gameObject != null)
					{
						gameObject.SetActive(_active);
					}
				}
			}

			public GameObjectItem(GameObject gameObject)
			{
				this.gameObject = gameObject;
				active = false;
			}
		}

		public string uid;

		public int count;

		public string goPath;

		public GameObject go;

		public bool loadOnStart;

		private List<GameObjectItem> items = new List<GameObjectItem>();

		public UnitsPullItem(string uid, int count, string goPath, bool loadOnStart)
		{
			this.uid = uid;
			this.count = count;
			this.goPath = goPath;
			this.loadOnStart = loadOnStart;
		}

		public void Reset(bool preload)
		{
			if (items != null)
			{
				items.Clear();
			}
			else
			{
				items = new List<GameObjectItem>();
			}
			if (!preload)
			{
				return;
			}
			if (go == null && loadOnStart)
			{
				go = Resources.Load(goPath) as GameObject;
			}
			if (!(go == null))
			{
				int num = 0;
				for (num = 0; num < count; num++)
				{
					GameObject gameObject = UnityEngine.Object.Instantiate(go) as GameObject;
					gameObject.transform.parent = tr;
					items.Add(new GameObjectItem(gameObject));
				}
			}
		}

		public GameObject GetItem()
		{
			int index = 0;
			bool flag = false;
			int i = 0;
			for (int num = items.Count; i < num; i++)
			{
				if (!items[i].active)
				{
					GameObjectItem gameObjectItem = items[i];
					index = i;
					flag = true;
					break;
				}
			}
			if (!flag)
			{
				index = createItem();
			}
			return freeItem(index);
		}

		private int createItem()
		{
			if (go == null)
			{
				go = Resources.Load(goPath) as GameObject;
			}
			if (go == null)
			{
				throw new Exception("No gameObject loaded at path: " + goPath);
			}
			GameObject gameObject = UnityEngine.Object.Instantiate(go) as GameObject;
			items.Add(new GameObjectItem(gameObject));
			return items.Count - 1;
		}

		private GameObject freeItem(int index)
		{
			if (items.Count <= index)
			{
				throw new Exception("Wrong length [" + index + "/" + items.Count + "]");
			}
			GameObjectItem gameObjectItem = items[index];
			gameObjectItem.active = true;
			if (gameObjectItem.gameObject == null)
			{
				return null;
			}
			return gameObjectItem.gameObject;
		}

		public void SetItem(GameObject g)
		{
			g.tag = string.Empty;
			int i = 0;
			for (int num = items.Count; i < num; i++)
			{
				GameObjectItem gameObjectItem = items[i];
				if (gameObjectItem.gameObject == g)
				{
					gameObjectItem.active = false;
					break;
				}
			}
		}
	}

	public UnitsPullItem[] items;

	public static Transform tr;

	public static UnitsPull instance;

	private bool noPull;

	public void OnEnable()
	{
		if (!Application.isPlaying)
		{
		}
	}

	public void OnDisable()
	{
		instance = null;
	}

	public void Awake()
	{
		if (Application.isPlaying)
		{
			instance = this;
			tr = base.transform;
			noPull = false;
			Reset(preload: false);
		}
	}

	public static void Reset(bool preload)
	{
		UnitsPull unitsPull = instance;
		UnitsPullItem[] array = unitsPull.items;
		foreach (UnitsPullItem unitsPullItem in array)
		{
			unitsPullItem.Reset(preload);
		}
	}

	public static GameObject Instantiate(string uid, string objectPath)
	{
		UnitsPull unitsPull = instance;
		UnitsPullItem[] array = unitsPull.items;
		foreach (UnitsPullItem unitsPullItem in array)
		{
			if (unitsPullItem != null && unitsPullItem.uid == uid)
			{
				return unitsPullItem.GetItem();
			}
		}
		GameObject gameObject = Resources.Load(objectPath) as GameObject;
		if (gameObject == null)
		{
			return null;
		}
		return UnityEngine.Object.Instantiate(gameObject) as GameObject;
	}

	public static void Destroy(string uid, GameObject go)
	{
		bool flag = false;
		UnitsPull unitsPull = instance;
		UnitsPullItem[] array = unitsPull.items;
		foreach (UnitsPullItem unitsPullItem in array)
		{
			if (unitsPullItem != null && unitsPullItem.uid == uid)
			{
				unitsPullItem.SetItem(go);
				flag = true;
			}
		}
		if (!flag)
		{
			UnityEngine.Object.Destroy(go);
		}
	}

	public static void Destroy(string uid, GameObject go, float time)
	{
		bool flag = false;
		UnitsPull unitsPull = instance;
		UnitsPullItem[] array = unitsPull.items;
		foreach (UnitsPullItem unitsPullItem in array)
		{
			if (unitsPullItem != null && unitsPullItem.uid == uid)
			{
				unitsPull.StartCoroutine(unitsPull.destroyYield(unitsPullItem, go, time));
				flag = true;
			}
		}
		if (!flag)
		{
			UnityEngine.Object.Destroy(go, time);
		}
	}

	public IEnumerator destroyYield(UnitsPullItem item, GameObject go, float time)
	{
		yield return new WaitForSeconds(time);
		item.SetItem(go);
	}
}
