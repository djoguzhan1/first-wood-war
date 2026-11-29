using System;
using UnityEngine;

[Serializable]
public class LastMapTrigger : MonoBehaviourExt
{
	[Serializable]
	public class PathPointLink
	{
		public PathPoint from;

		public PathPoint to;

		public virtual void Link()
		{
			from.nextPoint = new Transform[1];
			from.nextPoint[0] = to.transform;
			from.prevPointSize = 1;
			from.nextPointSize = 1;
		}
	}

	public GameObject metaballStone;

	public NeutralBotTrigger trigger;

	public PathPointLink[] linkPathPoints;

	[NonSerialized]
	private static LastMapTrigger instance;

	public virtual void Awake()
	{
		instance = this;
	}

	public static void Do()
	{
		instance.DoInternal();
	}

	private void DoInternal()
	{
		UnityEngine.Object.Destroy(metaballStone);
		int i = 0;
		PathPointLink[] array = linkPathPoints;
		for (int length = array.Length; i < length; i++)
		{
			array[i].Link();
		}
		trigger.OnTrigger();
	}
}
