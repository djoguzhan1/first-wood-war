using System;
using UnityEngine;

[Serializable]
public class FOW : MonoBehaviourExt
{
	[NonSerialized]
	public static bool isEnabled;

	public bool _isEnabled;

	public virtual void Start()
	{
		isEnabled = _isEnabled;
	}

	public virtual LayerMask enemyLayerMask()
	{
		return Players.getEnemiesLayerMask(App.playerId);
	}

	public virtual LayerMask alliesLayerMask()
	{
		return Players.getUnitLayerMask(App.playerId);
	}
}
