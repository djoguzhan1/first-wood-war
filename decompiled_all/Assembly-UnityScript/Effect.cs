using System;
using UnityEngine;

[Serializable]
public class Effect
{
	public static void play(EffectStyle style, GameObject @object, int playerId)
	{
		GameObject gameObject = ((GameObject)UnityEngine.Object.Instantiate(Resources.Load("Prefabs/Effect/" + style.ToString()) as GameObject)) as GameObject;
		gameObject.transform.parent = @object.transform;
		gameObject.transform.localPosition = Vector3.zero;
		gameObject.transform.localScale = Vector3.one;
		(((LinkerVillageCatch)gameObject.GetComponent(typeof(LinkerVillageCatch))) as LinkerVillageCatch).setColor(playerId);
		gameObject = null;
	}
}
