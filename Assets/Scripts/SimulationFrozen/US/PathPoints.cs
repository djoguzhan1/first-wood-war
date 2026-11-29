using System;
using System.Collections;
using System.Collections.Generic;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
[ExecuteInEditMode]
public class PathPoints : MonoBehaviourExt
{
	[NonSerialized]
	public static int pointsCount;

	[NonSerialized]
	public static Component[] points;

	[NonSerialized]
	public static PathPoints _pathPoints;

	[NonSerialized]
	public static Transform pathPoints;

	public List<PathPoint> prevPoints;

	public PathPoint[] allPoints;

	public bool each2each;

	public bool insEdit;

	public GameObject insContainer;

	public GameObject insPointsContainer;

	public GameObject insSwitchersContainer;

	public GameObject insVillagesContainer;

	public GameObject insBotsContainer;

	public GameObject insTowersContainer;

	public int insPointsCount;

	public int insSwitchersCount;

	public int insVillagesCount;

	public int insBotsCount;

	public int insTowersCount;

	public int insWorkerPlacesCount;

	public PathPoint prevWaypoint;

	[NonSerialized]
	private static Transform lastPPoint;

	[NonSerialized]
	private static Transform firstPPoint;

	public PathPoints()
	{
		prevPoints = new List<PathPoint>();
	}

	public virtual GameObject placePoint(Vector3 pos)
	{
		return placePoint(pos, string.Empty);
	}

	public virtual GameObject placePoint(Vector3 pos, string group)
	{
		return null;
	}

	public virtual WorkerTree[] getWorkerTrees(VillageMain villageMain)
	{
		int num = 0;
		WorkerTree workerTree = null;
		Component component = null;
		NetworkSolutionMultiplayerObject networkSolutionMultiplayerObject = null;
		Component[] componentsInChildren = insTowersContainer.GetComponentsInChildren(typeof(WorkerTree));
		IEnumerator enumerator = componentsInChildren.GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is Component))
			{
				obj = RuntimeServices.Coerce(obj, typeof(Component));
			}
			component = (Component)obj;
			workerTree = component as WorkerTree;
			networkSolutionMultiplayerObject = ((NetworkSolutionMultiplayerObject)component.GetComponent(typeof(NetworkSolutionMultiplayerObject))) as NetworkSolutionMultiplayerObject;
			if (villageMain == workerTree.villageMain && (networkSolutionMultiplayerObject.mode == NetworkSolutionMultiplayerObject.Mode.Both || (!NetworkSolutionView.onlineMode && networkSolutionMultiplayerObject.mode == NetworkSolutionMultiplayerObject.Mode.SingleplayerOnly) || (NetworkSolutionView.onlineMode && networkSolutionMultiplayerObject.mode == NetworkSolutionMultiplayerObject.Mode.MultiplayerOnly)))
			{
				num++;
			}
		}
		WorkerTree[] array = new WorkerTree[num];
		num = 0;
		IEnumerator enumerator2 = componentsInChildren.GetEnumerator();
		while (enumerator2.MoveNext())
		{
			object obj2 = enumerator2.Current;
			if (!(obj2 is Component))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(Component));
			}
			component = (Component)obj2;
			workerTree = component as WorkerTree;
			networkSolutionMultiplayerObject = ((NetworkSolutionMultiplayerObject)component.GetComponent(typeof(NetworkSolutionMultiplayerObject))) as NetworkSolutionMultiplayerObject;
			if (villageMain == workerTree.villageMain && (networkSolutionMultiplayerObject.mode == NetworkSolutionMultiplayerObject.Mode.Both || (!NetworkSolutionView.onlineMode && networkSolutionMultiplayerObject.mode == NetworkSolutionMultiplayerObject.Mode.SingleplayerOnly) || (NetworkSolutionView.onlineMode && networkSolutionMultiplayerObject.mode == NetworkSolutionMultiplayerObject.Mode.MultiplayerOnly)))
			{
				array[num] = workerTree;
				num++;
			}
		}
		return array;
	}

	public virtual BuildingPlace[] getTowers(VillageMain villageMain)
	{
		int num = 0;
		BuildingPlace buildingPlace = null;
		Component component = null;
		Component[] componentsInChildren = insTowersContainer.GetComponentsInChildren(typeof(BuildingPlace));
		IEnumerator enumerator = componentsInChildren.GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is Component))
			{
				obj = RuntimeServices.Coerce(obj, typeof(Component));
			}
			component = (Component)obj;
			buildingPlace = component as BuildingPlace;
			if (villageMain == buildingPlace.villageMain)
			{
				num++;
			}
		}
		BuildingPlace[] array = new BuildingPlace[num];
		num = 0;
		IEnumerator enumerator2 = componentsInChildren.GetEnumerator();
		while (enumerator2.MoveNext())
		{
			object obj2 = enumerator2.Current;
			if (!(obj2 is Component))
			{
				obj2 = RuntimeServices.Coerce(obj2, typeof(Component));
			}
			component = (Component)obj2;
			buildingPlace = component as BuildingPlace;
			if (villageMain == buildingPlace.villageMain)
			{
				array[num] = buildingPlace;
				num++;
			}
		}
		return array;
	}

	public virtual PathSwitcher[] getSwitchers()
	{
		Component[] componentsInChildren = insSwitchersContainer.GetComponentsInChildren(typeof(PathSwitcher));
		PathSwitcher[] array = new PathSwitcher[componentsInChildren.Length];
		int num = 0;
		int i = 0;
		Component[] array2 = componentsInChildren;
		for (int length = array2.Length; i < length; i++)
		{
			array[num] = array2[i] as PathSwitcher;
			num++;
		}
		return array;
	}

	public virtual VillageMain[] getVillages()
	{
		Component[] componentsInChildren = insVillagesContainer.GetComponentsInChildren(typeof(VillageMain));
		VillageMain[] array = new VillageMain[componentsInChildren.Length];
		int num = 0;
		int i = 0;
		Component[] array2 = componentsInChildren;
		for (int length = array2.Length; i < length; i++)
		{
			array[num] = array2[i] as VillageMain;
			num++;
		}
		return array;
	}

	public static void setConnection(PathPoint prevPoint, PathPoint currentPoint, bool each2each)
	{
		prevPoint.tag = "Untagged";
		if (!each2each && prevPoint.prevPoint.Length == 0)
		{
			prevPoint.tag = "FirstPathPoint";
		}
		Transform[] prevPoint2 = currentPoint.prevPoint;
		Transform[] nextPoint = prevPoint.nextPoint;
		currentPoint.prevPoint = new Transform[currentPoint.prevPoint.Length + 1];
		prevPoint.nextPoint = new Transform[prevPoint.nextPoint.Length + 1];
		for (int i = 0; i < prevPoint2.Length; i++)
		{
			currentPoint.prevPoint[i] = prevPoint2[i];
		}
		for (int j = 0; j < nextPoint.Length; j++)
		{
			prevPoint.nextPoint[j] = nextPoint[j];
		}
		currentPoint.prevPoint[currentPoint.prevPoint.Length - 1] = prevPoint.transform;
		prevPoint.nextPoint[prevPoint.nextPoint.Length - 1] = currentPoint.transform;
		currentPoint.prevPointSize = currentPoint.prevPoint.Length;
		prevPoint.nextPointSize = prevPoint.nextPoint.Length;
	}

	public static void startSwitchFromPoint(PathPoint p)
	{
		_pathPoints.prevWaypoint = p;
	}

	public virtual void onInspector()
	{
		Awake();
	}

	public virtual void Awake()
	{
		_pathPoints = null;
		points = null;
		_pathPoints = this;
		pathPoints = transform;
		points = GetComponentsInChildren(typeof(PathPoint)) as Component[];
		pointsCount = points.Length;
		allPoints = prevPoints.ToArray();
	}

	public static Transform Find(string ppName)
	{
		int num = 0;
		PathPoint[] array = _pathPoints.allPoints;
		int length = array.Length;
		object result;
		while (true)
		{
			if (num < length)
			{
				if (array[num].gameObject.name == ppName)
				{
					result = array[num].transform;
					break;
				}
				num++;
				continue;
			}
			result = null;
			break;
		}
		return (Transform)result;
	}

	public static Transform getLastPoint()
	{
		if (firstPPoint == null)
		{
			GameObject gameObject = GameObject.FindWithTag("LastPathPoint") as GameObject;
			if (gameObject != null)
			{
				lastPPoint = gameObject.transform;
			}
			gameObject = null;
		}
		return lastPPoint;
	}

	public static Transform getFirstPoint()
	{
		if (firstPPoint == null)
		{
			GameObject gameObject = GameObject.FindWithTag("FirstPathPoint") as GameObject;
			if (gameObject != null)
			{
				firstPPoint = gameObject.transform;
			}
			gameObject = null;
		}
		return firstPPoint;
	}

	public static float getPointWaitTime(Transform point)
	{
		PathPoint pathPoint = ((PathPoint)point.GetComponent(typeof(PathPoint))) as PathPoint;
		return (!pathPoint) ? 0f : UnityEngine.Random.Range(pathPoint.waitFrom, pathPoint.waitTo);
	}

	public static Transform getNearestPoint(Vector3 position, bool reverse)
	{
		Transform result = null;
		float num = float.MaxValue;
		float num2 = 0f;
		int i = 0;
		PathPoint[] array = _pathPoints.allPoints;
		for (int length = array.Length; i < length; i++)
		{
			if (array[i] != null && !array[i].neutral)
			{
				num2 = Vector3.Distance(position, array[i].transform.position);
				if (!(num2 >= num))
				{
					num = num2;
					result = array[i].transform;
				}
			}
		}
		return result;
	}

	public static Transform[] getPointsInRadius(Vector3 position, float radius)
	{
		List<Transform> list = new List<Transform>();
		int i = 0;
		PathPoint[] array = _pathPoints.allPoints;
		for (int length = array.Length; i < length; i++)
		{
			if (array[i] != null && !(Vector3.Distance(position, array[i].transform.position) > radius))
			{
				list.Add(array[i].transform);
			}
		}
		return list.ToArray();
	}

	public static Transform getPrevPoint(Transform currentPoint, bool reverse, int roadId)
	{
		return null;
	}

	public static Transform getNextPoint(Transform currentPointTr, bool reverse, int roadId, int playerId, Transform prevPointTr, int unitCost, int castleCount)
	{
		return getNextPoint(calcWin: true, currentPointTr, reverse, roadId, playerId, prevPointTr, unitCost, castleCount);
	}

	public static Transform getNextPoint(bool calcWin, Transform currentPointTr, bool reverse, int roadId, int playerId, Transform prevPointTr, int unitCost, int castleCount)
	{
		Transform transform = currentPointTr;
		PathPoint pathPoint = ((PathPoint)currentPointTr.GetComponent(typeof(PathPoint))) as PathPoint;
		object result;
		if (!pathPoint)
		{
			result = currentPointTr;
		}
		else
		{
			pathPoint.catchPoint(playerId, reverse, currentPointTr, prevPointTr);
			int num = default(int);
			bool flag = false;
			if (reverse)
			{
				if (pathPoint.prevPoint.Length > 0)
				{
					if (!Players.isBot(playerId) && ((bool)pathPoint.switcher || roadId > 0))
					{
						num = ((roadId <= 0) ? pathPoint.getSwitcherValue(pathPoint.prevPoint.Length) : (roadId - 1));
					}
					else
					{
						num = pathPoint.getSwitcherBotValue(pathPoint.prevPoint.Length);
						if (pathPoint.refreshReverse && pathPoint.reverse != reverse)
						{
							result = getNextPoint(calcWin, currentPointTr, pathPoint.reverse, roadId, playerId, prevPointTr, unitCost, castleCount);
							goto IL_02b4;
						}
					}
					if (pathPoint.prevPoint.Length - 1 < num)
					{
						num = 0;
					}
					flag = true;
					transform = pathPoint.prevPoint[num];
				}
			}
			else if (pathPoint.nextPoint.Length > 0)
			{
				if (!Players.isBot(playerId) && ((bool)pathPoint.switcher || roadId > 0))
				{
					num = ((roadId <= 0) ? pathPoint.getSwitcherValue(pathPoint.nextPoint.Length) : (roadId - 1));
				}
				else
				{
					num = pathPoint.getSwitcherBotValue(pathPoint.nextPoint.Length);
					if (pathPoint.refreshReverse && pathPoint.reverse != reverse)
					{
						result = getNextPoint(calcWin, currentPointTr, pathPoint.reverse, roadId, playerId, prevPointTr, unitCost, castleCount);
						goto IL_02b4;
					}
				}
				if (pathPoint.nextPoint.Length - 1 < num)
				{
					num = 0;
				}
				flag = true;
				transform = pathPoint.nextPoint[num];
			}
			if (!flag && calcWin)
			{
				if (reverse)
				{
					if (Players.castle1 != null && NetworkSolutionMain.isMe(playerId) && Players.castle1.unitInside(playerId, unitCost, castleCount))
					{
						Players.endGame(playerId);
					}
				}
				else if (Players.castle2 != null && NetworkSolutionMain.isMe(playerId) && Players.castle2.unitInside(playerId, unitCost, castleCount))
				{
					Players.endGame(playerId);
				}
				result = null;
			}
			else
			{
				if (!flag && !calcWin)
				{
					transform = null;
				}
				result = transform;
			}
		}
		goto IL_02b4;
		IL_02b4:
		return (Transform)result;
	}

	public static Transform getNextPoint2(Transform currentPointTr, bool reverse, int roadId, int playerId)
	{
		Transform transform = null;
		PathPoint pathPoint = ((PathPoint)currentPointTr.GetComponent(typeof(PathPoint))) as PathPoint;
		object result;
		if (!pathPoint)
		{
			result = null;
		}
		else
		{
			int num = default(int);
			if (reverse)
			{
				if (pathPoint.prevPoint.Length > 0)
				{
					num = ((playerId == 2 || (!pathPoint.switcher && roadId <= 0)) ? UnityEngine.Random.Range(0, pathPoint.prevPoint.Length) : ((roadId <= 0) ? pathPoint.getSwitcherValue(pathPoint.prevPoint.Length) : (roadId - 1)));
					if (pathPoint.prevPoint.Length < num)
					{
						num = 0;
					}
					PathPoint pathPoint2 = ((PathPoint)pathPoint.prevPoint[num].GetComponent(typeof(PathPoint))) as PathPoint;
					if (!pathPoint2)
					{
						result = null;
						goto IL_029f;
					}
					if (pathPoint2.prevPoint.Length > 0)
					{
						num = ((playerId == 2 || (!pathPoint.switcher && roadId <= 0)) ? UnityEngine.Random.Range(0, pathPoint2.prevPoint.Length) : ((roadId <= 0) ? pathPoint2.getSwitcherValue(pathPoint.prevPoint.Length) : (roadId - 1)));
						if (pathPoint.prevPoint.Length < num)
						{
							num = 0;
						}
						transform = pathPoint2.prevPoint[num];
					}
				}
			}
			else if (pathPoint.nextPoint.Length > 0)
			{
				num = ((!pathPoint.switcher && roadId <= 0) ? UnityEngine.Random.Range(0, pathPoint.nextPoint.Length) : ((roadId <= 0) ? pathPoint.getSwitcherValue(pathPoint.nextPoint.Length) : (roadId - 1)));
				if (pathPoint.nextPoint.Length < num)
				{
					num = 0;
				}
				PathPoint pathPoint3 = ((PathPoint)pathPoint.nextPoint[num].GetComponent(typeof(PathPoint))) as PathPoint;
				if (!pathPoint3)
				{
					result = null;
					goto IL_029f;
				}
				if (pathPoint3.nextPoint.Length > 0)
				{
					PathPoint pathPoint2 = default(PathPoint);
					num = ((!pathPoint3.switcher && roadId <= 0) ? UnityEngine.Random.Range(0, pathPoint3.nextPoint.Length) : ((roadId <= 0) ? pathPoint2.getSwitcherValue(pathPoint.nextPoint.Length) : (roadId - 1)));
					if (pathPoint.nextPoint.Length < num)
					{
						num = 0;
					}
					transform = pathPoint3.nextPoint[num];
				}
			}
			result = transform;
		}
		goto IL_029f;
		IL_029f:
		return (Transform)result;
	}

	public virtual void Main()
	{
	}
}
