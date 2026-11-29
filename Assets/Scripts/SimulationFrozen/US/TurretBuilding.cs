using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class TurretBuilding : NS
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024buildingProgress_00241482 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal GameObject _0024buildingEffectGO_00241483;

			internal BuildingEffect _0024buildingEffect_00241484;

			internal float _0024_0024929_00241485;

			internal Vector3 _0024_0024930_00241486;

			internal bool _0024destroy_00241487;

			internal TurretBuilding _0024self__00241488;

			public _0024(bool destroy, TurretBuilding self_)
			{
				_0024destroy_00241487 = destroy;
				_0024self__00241488 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (RuntimeServices.EqualityOperator(_0024self__00241488.turretInfo, null) || _0024self__00241488.turretInfo.place == null)
					{
						goto case 1;
					}
					_0024self__00241488.working = true;
					if (_0024destroy_00241487)
					{
						_0024self__00241488.turretInfo.place.onStartDestroy(_0024self__00241488.turretInfo.playerId);
					}
					else
					{
						_0024self__00241488.turretInfo.place.onStartBuild(_0024self__00241488.turretInfo.playerId);
					}
					if (!_0024destroy_00241487 && _0024self__00241488.sfxBuild != null)
					{
						_0024self__00241488.sfxBuild.Play();
					}
					_0024buildingEffectGO_00241483 = (GameObject)UnityEngine.Object.Instantiate(ObjectCache.getCache("Prefabs/Buildings/Main/BuildingEffect") as GameObject, _0024self__00241488.turretInfo.objectPosition, _0024self__00241488.turretInfo.objectRotation);
					_0024buildingEffect_00241484 = ((BuildingEffect)_0024buildingEffectGO_00241483.GetComponent(typeof(BuildingEffect))) as BuildingEffect;
					if ((bool)_0024buildingEffect_00241484)
					{
						_0024buildingEffect_00241484.start((!_0024destroy_00241487) ? _0024self__00241488.turretInfo.buildingTime : _0024self__00241488.turretInfo.destroyTime, _0024destroy_00241487);
					}
					_0024buildingEffect_00241484 = null;
					_0024buildingEffectGO_00241483 = null;
					_0024self__00241488.buildingTimeCurrent = 0f;
					goto case 2;
				case 2:
					if (_0024self__00241488.buildingTimeCurrent < 1f)
					{
						_0024self__00241488.buildingTimeCurrent += Time.deltaTime / ((!_0024destroy_00241487) ? _0024self__00241488.turretInfo.buildingTime : _0024self__00241488.turretInfo.destroyTime);
						float num = (_0024_0024929_00241485 = Mathf.Lerp(_0024self__00241488.startPositionY, _0024self__00241488.endPositionY, _0024self__00241488.buildingTimeCurrent));
						Vector3 vector = (_0024_0024930_00241486 = _0024self__00241488.transform.position);
						float num2 = (_0024_0024930_00241486.y = _0024_0024929_00241485);
						Vector3 vector2 = (_0024self__00241488.transform.position = _0024_0024930_00241486);
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					if (_0024destroy_00241487)
					{
						_0024self__00241488.buildingDestroyed(forUpgrade: false);
					}
					else
					{
						_0024self__00241488.buildingCompleted();
					}
					_0024self__00241488.working = false;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal bool _0024destroy_00241489;

		internal TurretBuilding _0024self__00241490;

		public _0024buildingProgress_00241482(bool destroy, TurretBuilding self_)
		{
			_0024destroy_00241489 = destroy;
			_0024self__00241490 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024destroy_00241489, _0024self__00241490);
		}
	}

	public Animation towerAnimation;

	private float startPositionY;

	private float endPositionY;

	private float buildingTimeCurrent;

	public bool working;

	private bool destroyProcessing;

	public TurretInfo turretInfo;

	public SFXEvent sfxBuild;

	public SFXEvent sfxDestroy;

	public virtual void initialize(BuildingMain buildingMain, TurretInfo turretInfo, bool towerUpgrade)
	{
		this.turretInfo = turretInfo;
		this.turretInfo.buildingMain = ((BuildingMain)GetComponent(typeof(BuildingMain))) as BuildingMain;
		startPositionY = transform.position.y;
		endPositionY = this.turretInfo.objectPosition.y - 0.5f;
		UnitMain oneUnitMain = this.turretInfo.buildingMain.materialChanger.getOneUnitMain();
		if (oneUnitMain != null)
		{
			oneUnitMain.unit.attack = this.turretInfo.attack;
			oneUnitMain.unit.damage = this.turretInfo.damage;
			oneUnitMain.unitMover.applyProperties();
		}
		int num = (int)Skills.getValue(this.turretInfo.playerId, "towers.health.lifes", this.turretInfo.health.lifes, SkillType.Plus);
		this.turretInfo.buildingMain.playerId = this.turretInfo.playerId;
		this.turretInfo.buildingMain.lifes = num;
		this.turretInfo.buildingMain.lifesMax = num;
		if (towerUpgrade)
		{
			if (sfxBuild != null)
			{
				sfxBuild.Play();
			}
			float y = endPositionY;
			Vector3 position = transform.position;
			float num2 = (position.y = y);
			Vector3 vector = (transform.position = position);
			buildingCompleted();
		}
		else
		{
			StartCoroutine_Auto(buildingProgress(destroy: false));
		}
	}

	public virtual IEnumerator buildingProgress(bool destroy)
	{
		return new _0024buildingProgress_00241482(destroy, this).GetEnumerator();
	}

	public virtual void buildingDestroyed(bool forUpgrade)
	{
		if (!forUpgrade)
		{
			turretInfo.place.onDestroy();
			if ((bool)turretInfo.villageMain)
			{
				turretInfo.villageMain.showHideBuildingZones();
			}
		}
		turretInfo.buildingMain.hideSelector();
		UnityEngine.Object.Destroy(gameObject);
	}

	public virtual void buildingCompleted()
	{
		turretInfo.place.turretBuilding = this;
		turretInfo.place.onBuild(turretInfo.playerId);
		turretInfo.buildingMain.startTurret(turretInfo);
		TurretGate turretGate = turretInfo.buildingMain.materialChanger.getTurretGate();
		if (turretGate != null)
		{
			turretGate.start();
		}
		turretGate = null;
	}

	public virtual void onDestroy(bool forUpgrade)
	{
		if (!destroyProcessing)
		{
			destroyProcessing = true;
			if (sfxDestroy != null)
			{
				sfxDestroy.Play();
			}
			if (forUpgrade)
			{
				buildingDestroyed(forUpgrade: true);
				return;
			}
			endPositionY = -15f;
			startPositionY = transform.position.y;
			StartCoroutine_Auto(buildingProgress(destroy: true));
		}
	}
}
