using System;
using Boo.Lang.Runtime;
using CompilerGenerated;
using UnityEngine;

[Serializable]
public class UnitCommon : NS
{
	protected Transform lastHitOwner;

	public int lastHitOwnerId;

	public virtual void showSpecial(string spec, Transform tr, bool building)
	{
		if (string.IsNullOrEmpty(spec))
		{
			return;
		}
		if (lastHitOwner != null)
		{
			if (building)
			{
				if (spec == UnitSpecial.captureUnitPrefab)
				{
					spec = string.Empty;
				}
				if (spec == UnitSpecial.healingPrefab)
				{
					spec = string.Empty;
				}
			}
			if (spec == UnitSpecial.healingPrefab || spec == UnitSpecial.rageDamagePrefab || spec == UnitSpecial.resourcesOnKillPrefab)
			{
				tr = lastHitOwner;
			}
			if (spec == UnitSpecial.captureUnitPrefab)
			{
				OnCapture(lastHitOwnerId);
				capture(lastHitOwnerId);
				captureLast();
				captureNet();
			}
			if (!(spec == UnitSpecial.freezePrefab))
			{
			}
		}
		if (!string.IsNullOrEmpty(spec))
		{
			UnitSpecial.showSpecial(spec, tr);
		}
	}

	public virtual bool hit(NetworkSolutionViewID hitOwner, StorageUnit branchLevel, float damage, string spec, float specValue)
	{
		Vector3 brLvl = Vector3.zero;
		if (!RuntimeServices.EqualityOperator(branchLevel, null))
		{
			brLvl = branchLevel.ToVector3();
		}
		hitCallRPC(hitOwner, brLvl, damage, spec, specValue);
		return true;
	}

	public virtual bool hit(UnitMain hitOwner, StorageUnit branchLevel, float damage, string spec, float specValue)
	{
		Vector3 brLvl = Vector3.zero;
		if (!RuntimeServices.EqualityOperator(branchLevel, null))
		{
			brLvl = branchLevel.ToVector3();
		}
		hitCallRPC(hitOwner.NSView.getViewID(), brLvl, damage, spec, specValue);
		return true;
	}

	public virtual void hitCallRPC(NetworkSolutionViewID hitOwner, Vector3 brLvl, float hitDamage, string spec, float specValue)
	{
		NSView.RPC(this as MonoBehaviour, new __UnitCommon_hitCallRPC_0024callable1_0024128_61__(hitRPC).Method, NSTargets.All, brLvl, hitDamage, hitOwner, spec, specValue);
	}

	[RPC]
	public virtual void hitRPC(Vector3 brLvl, float hitDamage, NetworkSolutionViewID hitOwner, string spec, float specValue)
	{
		lastHitOwner = null;
		if (!RuntimeServices.EqualityOperator(hitOwner, null))
		{
			NetworkSolutionView networkSolutionView = NetworkSolutionMain.Find(hitOwner) as NetworkSolutionView;
			if (networkSolutionView != null)
			{
				UnitMain unitMain = ((UnitMain)networkSolutionView.GetComponent(typeof(UnitMain))) as UnitMain;
				if (unitMain != null)
				{
					lastHitOwner = unitMain.transform;
					lastHitOwnerId = unitMain.playerId;
				}
			}
		}
		OnHit(new StorageUnit(brLvl), hitDamage, spec, specValue);
	}

	protected virtual void OnHit(StorageUnit branchLevel, float hitDamage, string spec, float specValue)
	{
	}

	protected virtual void OnCapture(int playerId)
	{
	}

	protected virtual void capture(int playerId)
	{
	}

	protected virtual void captureLast()
	{
	}

	protected virtual void captureNet()
	{
	}
}
