using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using CompilerGenerated;
using UnityEngine;
using UnityScript.Lang;

[Serializable]
public class UnitMain : UnitCommon
{
	[Serializable]
	public enum Type
	{
		Unit,
		Tower
	}

	[Serializable]
	public enum Aura
	{
		Speed,
		Damage,
		Shield
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024freeze_00241687 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal float _0024time_00241688;

			internal UnitMain _0024self__00241689;

			public _0024(float time, UnitMain self_)
			{
				_0024time_00241688 = time;
				_0024self__00241689 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024self__00241689.unitMover.freeze = true;
					result = (Yield(2, new WaitForSeconds(_0024time_00241688)) ? 1 : 0);
					break;
				case 2:
					_0024self__00241689.unitMover.freeze = false;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal float _0024time_00241690;

		internal UnitMain _0024self__00241691;

		public _0024freeze_00241687(float time, UnitMain self_)
		{
			_0024time_00241690 = time;
			_0024self__00241691 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024time_00241690, _0024self__00241691);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_reset_00241692 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal ICallable _0024callback_00241693;

			internal UnitMain _0024unitMain_00241694;

			internal UnitInstance _0024unitInstance_00241695;

			internal int _0024playerId_00241696;

			internal BuildingUnit _0024buildingUnit_00241697;

			internal VillageMain _0024villageMain_00241698;

			internal Transform _0024startPoint_00241699;

			internal UnitMain _0024self__00241700;

			public _0024(ICallable callback, UnitMain unitMain, UnitInstance unitInstance, int playerId, BuildingUnit buildingUnit, VillageMain villageMain, Transform startPoint, UnitMain self_)
			{
				_0024callback_00241693 = callback;
				_0024unitMain_00241694 = unitMain;
				_0024unitInstance_00241695 = unitInstance;
				_0024playerId_00241696 = playerId;
				_0024buildingUnit_00241697 = buildingUnit;
				_0024villageMain_00241698 = villageMain;
				_0024startPoint_00241699 = startPoint;
				_0024self__00241700 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					UnityEngine.Object.Destroy(((NavMeshAgent)_0024self__00241700.GetComponent(typeof(NavMeshAgent))) as NavMeshAgent);
					result = (YieldDefault(2) ? 1 : 0);
					break;
				case 2:
					_0024self__00241700.unitMover.reset();
					_0024callback_00241693.Call(new object[6] { _0024unitMain_00241694, _0024unitInstance_00241695, _0024playerId_00241696, _0024buildingUnit_00241697, _0024villageMain_00241698, _0024startPoint_00241699 });
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal ICallable _0024callback_00241701;

		internal UnitMain _0024unitMain_00241702;

		internal UnitInstance _0024unitInstance_00241703;

		internal int _0024playerId_00241704;

		internal BuildingUnit _0024buildingUnit_00241705;

		internal VillageMain _0024villageMain_00241706;

		internal Transform _0024startPoint_00241707;

		internal UnitMain _0024self__00241708;

		public _0024_reset_00241692(ICallable callback, UnitMain unitMain, UnitInstance unitInstance, int playerId, BuildingUnit buildingUnit, VillageMain villageMain, Transform startPoint, UnitMain self_)
		{
			_0024callback_00241701 = callback;
			_0024unitMain_00241702 = unitMain;
			_0024unitInstance_00241703 = unitInstance;
			_0024playerId_00241704 = playerId;
			_0024buildingUnit_00241705 = buildingUnit;
			_0024villageMain_00241706 = villageMain;
			_0024startPoint_00241707 = startPoint;
			_0024self__00241708 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024callback_00241701, _0024unitMain_00241702, _0024unitInstance_00241703, _0024playerId_00241704, _0024buildingUnit_00241705, _0024villageMain_00241706, _0024startPoint_00241707, _0024self__00241708);
		}
	}

	public bool worker;

	public VillageMain workerVillage;

	public Transform workerWeapon;

	public Transform workerLog;

	public Hashtable auras;

	public float auraSpeed;

	public float auraDamage;

	public bool setupMaterialsAuto;

	public bool neutral;

	public UnitMetaball metaball;

	public UnitBar bar;

	public Transform fire;

	public Type type;

	public bool canAttack;

	public bool bulletWithoutPhisics;

	public Trebuchet unitTrebuchet;

	public bool unitParticleFire;

	public TurretFireGate unitParticleObject;

	public string unitBullet;

	public bool isArcher;

	public Transform[] unitBulletInstantiate;

	public Transform[] mainObject;

	public string animationOnDie;

	public string animationOnRespawn;

	public Animation[] animationObject;

	private string animationGroup;

	private float animationGroupLength;

	public bool fireAccordingAnimation;

	public float fireSpeed;

	public int playerId;

	private bool reversePath;

	private bool realReverse;

	public int hitsCount;

	private int magicEffectIndex;

	private System.Collections.Generic.List<MagicEffect> magicEffect;

	public PlayerMain playerMain;

	public BuildingUnit unit;

	public UnitMover unitMover;

	public float lifesMax;

	public float currentSpeed;

	public bool markedToDestroy;

	public bool destroing;

	public MaterialChanger materialChanger;

	private Bullet[] bullet;

	private float shootTime;

	private float slowValue;

	private bool slowSpeed;

	public int netUnitTargetLastView;

	public UnitInstance netUnitTargetInstance;

	public Vector3 netUnitTarget;

	public Vector3 netUnitPosition;

	public Quaternion netUnitRotation;

	public UnitMover.UnitMoverState lastNetState;

	private bool syncPosition;

	public UnitMain()
	{
		auras = new Hashtable();
		setupMaterialsAuto = true;
		canAttack = true;
		fireAccordingAnimation = true;
		fireSpeed = 3f;
		magicEffect = new System.Collections.Generic.List<MagicEffect>();
		netUnitTarget = Vector3.zero;
		netUnitPosition = Vector3.zero;
		netUnitRotation = Quaternion.identity;
		lastNetState = UnitMover.UnitMoverState.WaitForGroup;
	}

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnVillageAdd += OnVillageAdd;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnVillageAdd -= OnVillageAdd;
	}

	public virtual void hide()
	{
		if (!RuntimeServices.EqualityOperator(mainObject, null) && mainObject.Length > 0)
		{
			int i = 0;
			Transform[] array = mainObject;
			for (int length = array.Length; i < length; i++)
			{
				array[i].gameObject.SetActive(value: false);
			}
		}
		if (bar != null)
		{
			bar.hide();
		}
	}

	public virtual void show()
	{
		if (!RuntimeServices.EqualityOperator(mainObject, null) && mainObject.Length > 0)
		{
			int i = 0;
			Transform[] array = mainObject;
			for (int length = array.Length; i < length; i++)
			{
				array[i].gameObject.SetActive(value: true);
			}
		}
		updateLifes();
	}

	private void OnVillageAdd()
	{
		if (unitMover != null)
		{
			unitMover.applyProperties();
		}
	}

	public virtual void setAura(Aura type, float radius, float perc)
	{
		setAuraRPC(type.ToString(), radius, perc);
	}

	public virtual void setAuraRPC(string type, float radius, float perc)
	{
		GameObject gameObject = null;
		UnitAura unitAura = null;
		if (!auras.ContainsKey(type))
		{
			gameObject = ((GameObject)UnityEngine.Object.Instantiate(ObjectCache.getCache("Prefabs/Units/Auras/Aura" + type) as GameObject)) as GameObject;
			gameObject.transform.parent = transform;
			unitAura = ((UnitAura)gameObject.GetComponent(typeof(UnitAura))) as UnitAura;
			unitAura.radius = radius;
			unitAura.value = perc;
			unitAura.type = type;
			unitAura.layerMask = unitMover.unitLayerMask;
			unitAura.unitMain = this;
			unitAura.init();
			auras.Add(type, gameObject);
		}
		else
		{
			object obj = auras[type];
			if (!(obj is GameObject))
			{
				obj = RuntimeServices.Coerce(obj, typeof(GameObject));
			}
			gameObject = (GameObject)obj;
			gameObject.transform.parent = transform;
			unitAura = ((UnitAura)gameObject.GetComponent(typeof(UnitAura))) as UnitAura;
			unitAura.radius = radius;
			unitAura.value = perc;
			unitAura.type = type;
			unitAura.layerMask = unitMover.unitLayerMask;
			unitAura.unitMain = this;
			unitAura.init();
		}
		unitAura = null;
		gameObject = null;
	}

	public virtual void applyMagic(string effectUID, bool isEnemyTerritory)
	{
		NSView.RPC(this as MonoBehaviour, new __UnitMain_applyMagic_0024callable2_0024182_61__(applyMagicRPC).Method, NSTargets.All, effectUID, isEnemyTerritory);
	}

	public virtual void applyMagicRPC(string effectUID, bool isEnemyTerritory)
	{
		magicEffect.Add(new MagicEffect(GlobalUnitList.getMagic(effectUID), isEnemyTerritory));
		GameObject gameObject = (GameObject)UnityEngine.Object.Instantiate(Resources.Load(GlobalUnitList.getMagic(effectUID).prefabPath) as GameObject, transform.position, transform.rotation);
		gameObject.transform.parent = transform;
		gameObject = null;
		if (playerId == App.playerId || Players.isBot(playerId))
		{
			magicEffect[magicEffectIndex].start(this);
		}
		magicEffectIndex++;
	}

	public virtual void Update()
	{
		if (this.magicEffect != null && this.magicEffect.Count > 0)
		{
			IEnumerator enumerator = UnityRuntimeServices.GetEnumerator(this.magicEffect);
			while (enumerator.MoveNext())
			{
				object obj = enumerator.Current;
				if (!(obj is MagicEffect))
				{
					obj = RuntimeServices.Coerce(obj, typeof(MagicEffect));
				}
				MagicEffect magicEffect = (MagicEffect)obj;
				magicEffect.update();
				UnityRuntimeServices.Update(enumerator, magicEffect);
			}
		}
		networkSyncPositionUpdate();
	}

	private void animationSpeed(string animationName, float speedDefault)
	{
		animationSpeed(animationName, speedDefault, animationName);
	}

	private void animationSpeed(string animationName, float speedDefault, string animationGroup)
	{
		if (animationObject == null || animationObject.Length == 0)
		{
			return;
		}
		float num = currentSpeed;
		if (animationGroup == "attack")
		{
			num = unit.attack.speed;
		}
		if (num == 0f)
		{
			num = 1f;
		}
		for (int i = 0; i < animationObject.Length; i++)
		{
			if ((bool)animationObject[i])
			{
				animationObject[i][animationName].speed = num / speedDefault;
			}
		}
	}

	public virtual void resetAnimationGroup()
	{
		animationGroup = string.Empty;
	}

	private bool animationGroupPlaying(string animationGroup)
	{
		return (this.animationGroup == animationGroup) ? true : false;
	}

	private void animationGroupSet(string animationGroup)
	{
		this.animationGroup = animationGroup;
		if ((bool)animationObject[0])
		{
			animationGroupLength = Time.time + animationObject[0].clip.length;
		}
	}

	public virtual bool playAnimation(string[] animationName, string animationGroup, float speedDefault)
	{
		int result;
		if (destroing)
		{
			result = 0;
		}
		else if (animationName == null)
		{
			result = 0;
		}
		else if (animationName.Length == 0)
		{
			result = 0;
		}
		else if (animationObject == null || animationObject.Length == 0)
		{
			result = 0;
		}
		else if (!animationGroupPlaying(animationGroup))
		{
			string animationName2 = animationName[UnityEngine.Random.Range(0, animationName.Length)];
			int num = 0;
			while (true)
			{
				if (num < animationObject.Length)
				{
					if (animationObject[num] != null)
					{
						AnimationClip clip = animationObject[num].GetClip(animationName2);
						if (clip == null)
						{
							result = 0;
							break;
						}
						animationObject[num].wrapMode = WrapMode.Loop;
						animationObject[num].CrossFade(animationName2, 0.3f, PlayMode.StopAll);
						animationObject[num][animationName2].wrapMode = WrapMode.Loop;
						if (!worker)
						{
							if (animationGroup == "attack")
							{
								animationObject[num].animateOnlyIfVisible = false;
								animationObject[num].cullingType = AnimationCullingType.AlwaysAnimate;
							}
							else
							{
								animationObject[num].animateOnlyIfVisible = true;
								animationObject[num].cullingType = AnimationCullingType.BasedOnRenderers;
							}
						}
					}
					num++;
					continue;
				}
				animationSpeed(animationName2, speedDefault, animationGroup);
				animationGroupSet(animationGroup);
				result = 1;
				break;
			}
		}
		else
		{
			result = 0;
		}
		return (byte)result != 0;
	}

	public virtual float playAnimation(string animationName, float speedDefault)
	{
		float result;
		if (animationObject == null || animationObject.Length == 0)
		{
			result = 0f;
		}
		else
		{
			for (int i = 0; i < animationObject.Length; i++)
			{
				animationObject[i].wrapMode = WrapMode.Once;
				animationObject[i].CrossFade(animationName, 0.3f, PlayMode.StopAll);
				animationObject[i][animationName].wrapMode = WrapMode.Once;
			}
			animationSpeed(animationName, speedDefault);
			result = animationObject[0].clip.length;
		}
		return result;
	}

	public virtual float playAnimationLoop(string animationName, float speedDefault)
	{
		float result;
		if (animationObject == null || animationObject.Length == 0)
		{
			result = 0f;
		}
		else
		{
			for (int i = 0; i < animationObject.Length; i++)
			{
				animationObject[i].wrapMode = WrapMode.Loop;
				animationObject[i].CrossFade(animationName, 0.3f, PlayMode.StopAll);
				animationObject[i][animationName].wrapMode = WrapMode.Loop;
			}
			animationSpeed(animationName, speedDefault);
			result = animationObject[0].clip.length;
		}
		return result;
	}

	public virtual bool stopAnimation()
	{
		int result;
		if (animationObject == null || animationObject.Length == 0)
		{
			result = 0;
		}
		else
		{
			for (int i = 0; i < animationObject.Length; i++)
			{
				animationObject[i].Stop();
			}
			result = 1;
		}
		return (byte)result != 0;
	}

	public virtual void resetReverse()
	{
		reversePath = realReverse;
	}

	public virtual void reverseReverse()
	{
		realReverse = reversePath;
		reversePath = !reversePath;
	}

	public virtual bool getReverse()
	{
		return reversePath;
	}

	public virtual float getSightRange()
	{
		float result;
		if (worker)
		{
			result = unit.attack.sightRange;
		}
		else
		{
			float num = Skills.getValue(playerId, "units.attack.range", unit.attack.sightRange, SkillType.Plus);
			if (isArcher)
			{
				float attackRange = getAttackRange();
				if (!(num <= attackRange))
				{
					num = attackRange;
				}
			}
			result = num;
		}
		return result;
	}

	public virtual float getAttackRange()
	{
		return worker ? unit.attack.maxRange : ((!isArcher) ? unit.attack.maxRange : Skills.getValue(playerId, "units.attack.range", unit.attack.maxRange, SkillType.Plus));
	}

	public virtual float getMinAttackRange()
	{
		return unit.attack.minRange;
	}

	public virtual float getDamage()
	{
		float num = UnityEngine.Random.Range(unit.damage.from, unit.damage.to);
		float village = playerMain.getVillage(VillageMain.SpecialKey.Damage);
		num += Math.pc(num, village);
		float value;
		if (worker)
		{
			int num2 = playerId;
			if (Players.isBot(playerId))
			{
				num2 = 1;
			}
			value = Skills.getValue(num2, "workers.attack.damage", num, SkillType.Plus);
		}
		else
		{
			value = Skills.getValue(playerId, "units.damage.range", num, SkillType.Plus);
		}
		return value;
	}

	public virtual float getAngularSpeed()
	{
		return (unit.movement != null) ? unit.movement.angularSpeed : 0f;
	}

	public virtual float getAcceleration()
	{
		return (unit.movement != null) ? unit.movement.acceleration : 0f;
	}

	public virtual float getSpeed()
	{
		float result;
		if (unit.movement == null)
		{
			result = 0f;
		}
		else
		{
			currentSpeed = UnityEngine.Random.Range(unit.movement.speedFrom, unit.movement.speedTo);
			if (worker)
			{
				int num = playerId;
				if (Players.isBot(playerId))
				{
					num = 1;
				}
				currentSpeed = Skills.getValue(num, "workers.movement.speed", currentSpeed, SkillType.Plus);
			}
			else
			{
				currentSpeed = Skills.getValue(playerId, "units.movement.speed", currentSpeed, SkillType.Plus);
			}
			float num2 = currentSpeed;
			float num3 = num2 * getLifesProc() / 100f;
			float num4 = num2 - num3;
			if (!(num4 <= 0f))
			{
				float num5 = 0f;
				if (!worker)
				{
					num5 = Skills.getValue(playerId, "units.movement.slowSpeed", num4, SkillType.Minus);
				}
				currentSpeed = num3 + (num4 - num5);
			}
			else
			{
				currentSpeed = num3;
			}
			if (!(currentSpeed >= 3f))
			{
				currentSpeed = 3f;
			}
			if (!(auraSpeed <= 0f))
			{
				currentSpeed += auraSpeed;
			}
			if (slowSpeed)
			{
				currentSpeed = slowValue;
			}
			if (playerMain != null)
			{
				float village = playerMain.getVillage(VillageMain.SpecialKey.Speed);
				currentSpeed += Math.pc(currentSpeed, village);
			}
			result = currentSpeed;
		}
		return result;
	}

	public virtual int getOwner()
	{
		return playerId;
	}

	private void initBullet()
	{
		if (!isArcher || string.IsNullOrEmpty(unitBullet))
		{
			return;
		}
		int num = 0;
		bool flag = false;
		if (unitMover.reloadSlot > 0)
		{
			flag = true;
		}
		int num2 = 0;
		for (num = 0; num < unitBulletInstantiate.Length; num++)
		{
			if (!flag || num == unitMover.reloadSlot - 1)
			{
				num2++;
			}
		}
		bullet = new Bullet[num2];
		if (unitTrebuchet != null)
		{
			return;
		}
		GameObject gameObject = null;
		num2 = 0;
		for (num = 0; num < unitBulletInstantiate.Length; num++)
		{
			if (!flag || num == unitMover.reloadSlot - 1)
			{
				gameObject = UnitsPull.Instantiate("bullet" + unitBullet, "Prefabs/Bullets/" + unitBullet);
				gameObject.transform.position = unitBulletInstantiate[num].position;
				gameObject.transform.rotation = unitBulletInstantiate[num].rotation;
				gameObject.transform.parent = unitBulletInstantiate[num];
				gameObject.transform.localPosition = Vector3.zero;
				bullet[num2] = ((Bullet)gameObject.GetComponent(typeof(Bullet))) as Bullet;
				bullet[num2].Reset(unitBullet);
				if (!NetworkSolutionMain.isMe(playerId))
				{
					bullet[num2].isFake = true;
				}
				num2++;
			}
		}
	}

	public virtual void reload()
	{
		if (App.godMode != App.GodMode.All && App.godMode != App.GodMode.AllWithoutTrebuchet)
		{
			initBullet();
		}
	}

	public virtual void stopHit()
	{
		if (unitParticleFire)
		{
			int i = 0;
			Transform[] array = unitBulletInstantiate;
			for (int length = array.Length; i < length; i++)
			{
				array[i].particleSystem.Stop();
			}
			if (unitParticleObject != null)
			{
				StartCoroutine_Auto(unitParticleObject.close());
			}
		}
	}

	public virtual void hit()
	{
		if (App.godMode == App.GodMode.All || App.godMode == App.GodMode.AllWithoutTrebuchet)
		{
			return;
		}
		bool flag = false;
		if (!NetworkSolutionMain.isMe(playerId))
		{
			flag = true;
		}
		if (!fireAccordingAnimation)
		{
			if (type == Type.Tower)
			{
				GlobalEvents.OnGateFire(playerId, (((TurretBuilding)transform.parent.GetComponent(typeof(TurretBuilding))) as TurretBuilding).turretInfo);
			}
			if (!(Time.time >= shootTime))
			{
				return;
			}
			shootTime = Time.time + fireSpeed;
			if (unitParticleFire)
			{
				if (unitParticleObject != null)
				{
					StartCoroutine_Auto(unitParticleObject.open());
				}
				int i = 0;
				Transform[] array = unitBulletInstantiate;
				for (int length = array.Length; i < length; i++)
				{
					array[i].LookAt(unitMover.targets.attackTarget);
					array[i].particleSystem.startSpeed = getAttackRange();
					array[i].particleSystem.Play();
				}
			}
			initBullet();
			if (sfx != null)
			{
				sfx.OnClick();
			}
		}
		else
		{
			GlobalEvents.OnUnitFire(playerId, unit);
		}
		float num = getDamage();
		string text = string.Empty;
		float specValue = 0f;
		if (!flag)
		{
			UnitInstance unitInstance = unitMover.targets.unitInstance;
			if (unitInstance == null)
			{
				return;
			}
			StorageUnit enemyUnit = new StorageUnit(unitInstance.getBranch(), unitInstance.getLevel(), unitInstance.getType());
			SpecialItemConfig specialItemConfig = null;
			specialItemConfig = UnitSpecial.getHitDamage(unit, enemyUnit);
			if (specialItemConfig != null && specialItemConfig.getSpecialResultChance())
			{
				text = UnitSpecial.critPrefab;
				num += specialItemConfig.getValue(num);
			}
			specialItemConfig = UnitSpecial.getHealing(unit, num, unitInstance.lifes);
			if (specialItemConfig != null && specialItemConfig.getSpecialResultChance())
			{
				healing(specialItemConfig.getValue(unit.health.lifes), UnitSpecial.healingPrefab);
			}
			specialItemConfig = UnitSpecial.getHealingFriends(unit);
			if (specialItemConfig != null)
			{
				healingRadius(specialItemConfig.getValue(), specialItemConfig.getRadius(), UnitSpecial.healingRadiusPrefab);
			}
			specialItemConfig = UnitSpecial.getCastUnit(unit);
			if (specialItemConfig != null)
			{
				if (Players._players.test)
				{
					TestUnitRun.instance.unitCast(transform, specialItemConfig.getUnit(), playerId);
				}
				else
				{
					playerMain.getBuildingMain().unitCast(transform, specialItemConfig.getUnit());
				}
			}
			if (!unitInstance.isBuilding())
			{
				specialItemConfig = UnitSpecial.getCaptureUnit(unit);
				if (specialItemConfig != null)
				{
					text = UnitSpecial.captureUnitPrefab;
					specialItemConfig = UnitSpecial.getUncaptureUnit(unitInstance.getBuildingUnit());
					if (specialItemConfig != null)
					{
						text = UnitSpecial.uncaptureUnitPrefab;
					}
				}
			}
			specialItemConfig = UnitSpecial.getRageDamage(unit, lifesMax);
			if (specialItemConfig != null && specialItemConfig.getSpecialResultChance())
			{
				text = UnitSpecial.rageDamagePrefab;
				num += specialItemConfig.getValue(num);
			}
			specialItemConfig = UnitSpecial.getResourcesOnKill(unit, num, unitInstance.lifes);
			if (specialItemConfig != null && specialItemConfig.getSpecialResultChance())
			{
				text = UnitSpecial.resourcesOnKillPrefab;
				playerMain.resources.mining(specialItemConfig.getResources());
			}
			if (!unitInstance.isBuilding())
			{
				specialItemConfig = UnitSpecial.getFreeze(unit);
				if (specialItemConfig != null)
				{
					text = UnitSpecial.freezePrefab;
					specValue = specialItemConfig.getValue();
				}
			}
			specialItemConfig = null;
		}
		if (!string.IsNullOrEmpty(unitBullet))
		{
			if (bullet != null)
			{
				for (int j = 0; j < bullet.Length; j++)
				{
					if (unitTrebuchet != null)
					{
						if (unitMover.targets.attackTarget != null)
						{
							unitTrebuchet.playerId = playerId;
							unitTrebuchet.bulletPoint = unitBulletInstantiate[j];
							unitTrebuchet.initUnit();
							unitTrebuchet.unitFire(unitMover.targets.attackTarget.position, 2, num);
							unitTrebuchet.reload();
						}
						unitTrebuchet.hit();
					}
					else
					{
						bullet[j].init();
						bullet[j].isFake = flag;
						bullet[j].fire(playerId, NSView.getViewID(), unitMover.targets.attackTarget.position + Misc.getColliderSize(unitMover.targets.attackTarget, MiscColliderSize.YOnly) / 2f, unit.branchLevel, num, text, specValue, bulletWithoutPhisics, unitMover.targets.attackTarget);
					}
				}
			}
		}
		else
		{
			if (flag || unitMover.targets.attackTarget == null)
			{
				return;
			}
			if (unitMover.targets.unitInstance != null && unitMover.targets.unitInstance.isUnit())
			{
				if (text == UnitSpecial.captureUnitPrefab && unitMover.targets.unitInstance.getPlayerIdUnitMain.worker)
				{
					text = string.Empty;
				}
				unitMover.targets.unitInstance.getPlayerIdUnitMain.hit(this, unit.branchLevel, num, text, specValue);
			}
			else if (unitMover.targets.unitInstance != null && unitMover.targets.unitInstance.isBuilding())
			{
				unitMover.targets.unitInstance.getPlayerIdBuildingMain.hit(this, unit.branchLevel, num, text, specValue);
			}
			else
			{
				WorkerTree workerTree = ((WorkerTree)unitMover.targets.attackTarget.GetComponent(typeof(WorkerTree))) as WorkerTree;
				if (workerTree != null)
				{
					float num2 = workerTree.hit(num);
					if (!(num2 <= 0f))
					{
						if (workerVillage != null && !workerVillage.workerHit(this, num2))
						{
							unitMover.orders.moveToVillage();
						}
					}
					else if (!workerTree.canHit(this))
					{
						unitMover.orders.moveToVillage();
					}
				}
			}
		}
		if (text == UnitSpecial.freezePrefab)
		{
			unitMover.targets.attackTarget = null;
		}
	}

	public override void OnHit(StorageUnit branchLevel, float hitDamage, string spec, float specValue)
	{
		if (this == null || destroing || markedToDestroy || !gameObject.activeSelf)
		{
			return;
		}
		Transform tr = transform;
		if (!RuntimeServices.EqualityOperator(branchLevel, null))
		{
			SpecialItemConfig blockDamage = UnitSpecial.getBlockDamage(unit, branchLevel);
			if (blockDamage != null && blockDamage.getSpecialResultChance())
			{
				UnitSpecial.showSpecial(UnitSpecial.blockDamagePrefab, tr);
				hitDamage -= blockDamage.getValue(hitDamage);
				if (!(hitDamage >= 0f))
				{
					hitDamage = 0f;
				}
			}
			else
			{
				showSpecial(spec, tr, building: false);
			}
		}
		else
		{
			showSpecial(spec, tr, building: false);
		}
		if (spec == UnitSpecial.freezePrefab)
		{
			StartCoroutine_Auto(freeze(specValue));
			unitMover.targets.attackTarget = null;
		}
		unit.health.hit(hitDamage);
		if (!(unit.health.lifes <= lifesMax))
		{
			unit.health.lifes = lifesMax;
		}
		updateLifes();
		unitMover.applyProperties();
		if (NetworkSolutionMain.isMe(playerId) && !(unit.health.lifes > 0f))
		{
			destroy();
		}
	}

	public virtual void teleport(bool switcher, Vector3 pointPosition)
	{
		NSView.RPC(this as MonoBehaviour, new __UnitMain_teleport_0024callable9_00241084_61__(teleportRPC).Method, NSTargets.All, switcher, pointPosition);
	}

	[RPC]
	public virtual void teleportRPC(bool switcher, Vector3 pointPosition)
	{
		unitMover.teleportRPC(switcher, pointPosition);
	}

	public virtual IEnumerator freeze(float time)
	{
		return new _0024freeze_00241687(time, this).GetEnumerator();
	}

	public virtual void slow(float value)
	{
		NSView.RPC(this as MonoBehaviour, new __UnitMain_slow_0024callable10_00241109_61__(slowRPC).Method, NSTargets.All, value);
	}

	[RPC]
	public virtual void slowRPC(float value)
	{
		slowValue = value;
		slowSpeed = true;
		unitMover.applyProperties();
	}

	public virtual void stopSlow()
	{
		NSView.RPC(this as MonoBehaviour, new __VillageMain_upgradeVillage_0024callable8_0024755_69__(stopSlowRPC).Method, NSTargets.All);
	}

	[RPC]
	public virtual void stopSlowRPC()
	{
		slowSpeed = false;
		unitMover.applyProperties();
	}

	public virtual void healingRadius(float perc, float radius, string spec)
	{
		Collider[] array = null;
		UnitInstance unitInstance = null;
		Collider collider = null;
		array = Physics.OverlapSphere(transform.position, radius, unitMover.unitLayerMask);
		if (array.Length <= 0)
		{
			return;
		}
		IEnumerator enumerator = array.GetEnumerator();
		while (enumerator.MoveNext())
		{
			object obj = enumerator.Current;
			if (!(obj is Collider))
			{
				obj = RuntimeServices.Coerce(obj, typeof(Collider));
			}
			collider = (Collider)obj;
			unitInstance = ((UnitInstance)collider.GetComponent(typeof(UnitInstance))) as UnitInstance;
			if ((bool)unitInstance && unitInstance.getOwner() != 0 && unitInstance.getOwner() == playerId)
			{
				NSView.RPC(this as MonoBehaviour, new __UnitMain_healingRadius_0024callable11_00241152_93__(healingPercRPC).Method, NSTargets.All, perc, spec);
			}
		}
	}

	[RPC]
	public virtual void healingPercRPC(float value, string spec)
	{
		float num = Math.pc(unit.health.lifes, value);
		OnHit(null, 0f - num, spec, 0f);
	}

	public virtual void healing(float value, string spec)
	{
		NSView.RPC(this as MonoBehaviour, new __UnitMain_healingRadius_0024callable11_00241152_93__(healingRPC).Method, NSTargets.All, value, spec);
	}

	[RPC]
	public virtual void healingRPC(float value, string spec)
	{
		OnHit(null, 0f - value, spec, 0f);
	}

	public virtual float getLifesProc()
	{
		return (lifesMax != 0f) ? (unit.health.lifes * 100f / lifesMax) : 0f;
	}

	public virtual void updateLifes()
	{
		if (bar != null)
		{
			bar.setValue(getLifesProc());
		}
	}

	public virtual void destroy()
	{
		destroy(withBonus: true);
	}

	public virtual void destroy(bool withBonus)
	{
		if (NetworkSolutionMain.isMe(playerId))
		{
			destroyGlobalRPC(withBonus);
		}
	}

	private void destroyGlobalRPC(bool withBonus)
	{
		NSView.RPC(this as MonoBehaviour, new __UnitMain_destroyGlobalRPC_0024callable12_00241220_61__(destroyRPC).Method, NSTargets.All, withBonus);
	}

	[RPC]
	public virtual void destroyRPC(bool withBonus)
	{
		if (markedToDestroy)
		{
			return;
		}
		markedToDestroy = true;
		if (metaball != null)
		{
			metaball.OnDestroy();
		}
		if (!destroing && !Players._players.test)
		{
			if (playerMain != null)
			{
				playerMain.resetMinimapPoint();
			}
			GlobalEvents.OnUnitDie(playerId, lastHitOwnerId, this as UnitCommon);
		}
		if (!Players._players.test && withBonus && (playerId != lastHitOwnerId || Players.isBot(lastHitOwnerId)))
		{
			Players.addBonus(lastHitOwnerId, unit.dieCost);
		}
		bool flag = unit.health.regenerateCount > 0;
		if (this.gameObject != null)
		{
			if (bar != null)
			{
				bar.hide();
			}
			if (flag)
			{
				BuildingMain buildingMain = playerMain.getBuildingMain();
				if (buildingMain != null)
				{
					buildingMain.unitCast(transform.position, new StorageUnit(unit.branch, unit.level, UnitDataBranchType.Unit), unit.health.regenerateTime);
				}
			}
			GameObject gameObject = UnitsPull.Instantiate("die" + unit.prefabDieBranchIndex + "-" + unit.prefabDieUnitIndex, unit.diePrefabPath);
			if (gameObject != null)
			{
				UnitsPullDestroyTimed unitsPullDestroyTimed = null;
				unitsPullDestroyTimed = ((UnitsPullDestroyTimed)gameObject.GetComponent(typeof(UnitsPullDestroyTimed))) as UnitsPullDestroyTimed;
				if (unitsPullDestroyTimed != null)
				{
					unitsPullDestroyTimed.destroy(unit.health.regenerateTime + 2.5f);
				}
				unitsPullDestroyTimed = null;
				gameObject.transform.position = transform.position;
				gameObject.transform.rotation = Quaternion.Euler(0f, UnityEngine.Random.Range(0f, 360f), 0f);
			}
			gameObject = null;
			if (worker && workerVillage != null)
			{
				workerVillage.onWorkerDie(this);
			}
			UnitsPull.Destroy(unit.uniqueId, this.gameObject);
		}
		destroing = true;
		if (worker && workerVillage.playerId == playerId)
		{
			workerVillage.updateWorkers();
		}
	}

	public virtual void Awake()
	{
		if (neutral)
		{
			onUnitInit();
		}
		unitMover = ((UnitMover)GetComponent(typeof(UnitMover))) as UnitMover;
	}

	public virtual void onUnitInit()
	{
		BuildingUnit buildingUnit = new BuildingUnit(unit);
		onCreate(playerId, buildingUnit);
	}

	public virtual void onUnitInit(TurretInfo turretInfo)
	{
		BuildingUnit buildingUnit = new BuildingUnit(turretInfo.attack, turretInfo.damage);
		onCreate(playerId, buildingUnit);
	}

	public virtual void setupMaterial(int playerId)
	{
		setupMaterial(playerId, bump: false);
	}

	public virtual void setupMaterial(int playerId, bool bump)
	{
		if (setupMaterialsAuto && materialChanger != null)
		{
			materialChanger.changeUnit(playerId);
		}
	}

	public override void OnCapture(int newPlayerId)
	{
		GlobalEvents.OnUnitDie(playerId, newPlayerId, this as UnitCommon);
	}

	public override void capture(int newPlayerId)
	{
		playerId = newPlayerId;
		playerMain = Players.getMain(newPlayerId);
		setupMaterial(newPlayerId);
		reversePath = Players.reversePath(newPlayerId);
		realReverse = reversePath;
		if (unitTrebuchet != null)
		{
			unitTrebuchet.playerId = newPlayerId;
		}
		if (!Players.isBot(playerId))
		{
			UpgradesSpecial.UpdateUnit(unit);
		}
	}

	public override void captureNet()
	{
		unitMover.lastInit();
	}

	public override void captureLast()
	{
		gameObject.layer = Players.getUnitsLayerMask(playerId);
		unitMover.init();
	}

	public virtual void reset(ICallable callback, UnitMain unitMain, UnitInstance unitInstance, int playerId, BuildingUnit buildingUnit, VillageMain villageMain, Transform startPoint)
	{
		this.playerId = 0;
		destroing = false;
		markedToDestroy = false;
		worker = false;
		workerVillage = null;
		captureLast();
		stopHit();
		if (bar != null)
		{
			bar.setValue(100f);
		}
		StartCoroutine(_reset(callback, unitMain, unitInstance, playerId, buildingUnit, villageMain, startPoint));
	}

	private IEnumerator _reset(ICallable callback, UnitMain unitMain, UnitInstance unitInstance, int playerId, BuildingUnit buildingUnit, VillageMain villageMain, Transform startPoint)
	{
		return new _0024_reset_00241692(callback, unitMain, unitInstance, playerId, buildingUnit, villageMain, startPoint, this).GetEnumerator();
	}

	public virtual void onCreate(int pid, BuildingUnit buildingUnit)
	{
		unit = buildingUnit;
		if (unit.health != null)
		{
			lifesMax = unit.health.lifes;
		}
		capture(pid);
		gameObject.name = "Unit" + buildingUnit.iconIndex + "Player" + playerId;
		if (bar != null)
		{
			bar.init();
			bar.setValue(100f);
		}
		stopHit();
		if (type == Type.Unit)
		{
			if (isArcher)
			{
				float value = Skills.getValue(playerId, "units.attack.range", unit.attack.maxRange, SkillType.Plus);
				float num = Skills.getValue(playerId, "units.attack.range", unit.attack.sightRange, SkillType.Plus);
				float value2 = Skills.getValue(playerId, "units.damage.range", unit.damage.from, SkillType.Plus);
				if (!(num <= value))
				{
					num = value;
				}
				unit.attack.maxRange = value;
				unit.attack.sightRange = num;
				unit.damage.from = value2;
				unit.damage.to = value2;
			}
			float num2 = 0f;
			float num3 = 0f;
			if (worker)
			{
				int num4 = playerId;
				if (Players.isBot(playerId))
				{
					num4 = 1;
				}
				num2 = Skills.getValue(num4, "workers.movement.speed", unit.movement.speedFrom, SkillType.Plus);
				num3 = unit.health.lifes;
			}
			else
			{
				num2 = Skills.getValue(playerId, "units.movement.speed", unit.movement.speedFrom, SkillType.Plus);
				num3 = Skills.getValue(playerId, "units.health.lifes", unit.health.lifes, SkillType.Plus);
			}
			if (playerMain != null)
			{
				float village = playerMain.getVillage(VillageMain.SpecialKey.Lifes);
				num3 += Math.pc(num3, village);
			}
			unit.health.lifes = num3;
			lifesMax = num3;
			unit.movement.speedFrom = num2;
			unit.movement.speedTo = num2;
		}
		else
		{
			float value3 = Skills.getValue(playerId, "towers.attack.range", unit.attack.maxRange, SkillType.Plus);
			float num5 = Skills.getValue(playerId, "towers.attack.range", unit.attack.sightRange, SkillType.Plus);
			float value4 = Skills.getValue(playerId, "towers.damage.range", unit.damage.from, SkillType.Plus);
			if (!(num5 <= value3))
			{
				num5 = value3;
			}
			unit.attack.maxRange = value3;
			unit.attack.sightRange = num5;
			unit.damage.from = value4;
			unit.damage.to = value4;
		}
		if (!RuntimeServices.EqualityOperator(mainObject, null) && mainObject.Length > 0 && materialChanger != null)
		{
			animationObject = materialChanger.animations;
		}
		captureLast();
		updateLifes();
		if (NetworkSolutionMain.isMe(playerId))
		{
			SpecialItemConfig specialItemConfig = UnitSpecial.getAuraSpeed(unit);
			if (specialItemConfig != null)
			{
				setAura(Aura.Speed, specialItemConfig.getRadius(), specialItemConfig.getValue());
			}
			SpecialItemConfig specialItemConfig2 = UnitSpecial.getAuraDamage(unit);
			if (specialItemConfig2 != null)
			{
				setAura(Aura.Damage, specialItemConfig2.getRadius(), specialItemConfig2.getValue());
			}
			SpecialItemConfig auraShield = UnitSpecial.getAuraShield(unit);
			if (auraShield != null)
			{
				setAura(Aura.Shield, auraShield.getRadius(), auraShield.getValue());
			}
		}
	}

	public virtual void networkSyncPositionUpdate()
	{
		if (syncPosition)
		{
			unitMover.tr.position = Vector3.Lerp(unitMover.tr.position, netUnitPosition, Time.deltaTime);
		}
	}

	[RPC]
	public virtual void syncUnitPositionRPC(Vector3 unitPosition, Quaternion unitRotation, Vector3 unitTarget, int state, NetworkSolutionViewID unitViewId)
	{
		netUnitPosition = unitPosition;
		netUnitRotation = unitRotation;
		if (!worker && !unit.envNeutral)
		{
			playerMain.updateMinimapPoint(netUnitPosition);
		}
		UnitMover.UnitMoverState stateEnum = unitMover.getStateEnum(state);
		if (!RuntimeServices.EqualityOperator(unitViewId, null))
		{
			if (netUnitTargetLastView != unitViewId.id)
			{
				NetworkSolutionView networkSolutionView = NetworkSolutionMain.Find(unitViewId) as NetworkSolutionView;
				if (networkSolutionView != null)
				{
					UnitInstance unitInstance = ((UnitInstance)networkSolutionView.GetComponent(typeof(UnitInstance))) as UnitInstance;
					if (unitInstance != null)
					{
						netUnitTargetInstance = unitInstance;
						if (netUnitTargetInstance != null)
						{
							unitTarget = netUnitTargetInstance.transform.position;
							netUnitTargetLastView = unitViewId.id;
						}
					}
					else
					{
						netUnitTargetInstance = null;
					}
				}
				else
				{
					netUnitTargetInstance = null;
				}
			}
			else if (netUnitTargetInstance != null)
			{
				unitTarget = netUnitTargetInstance.transform.position;
			}
		}
		else
		{
			netUnitTargetInstance = null;
		}
		netUnitTarget = unitTarget;
		unitMover.state = stateEnum;
		if (unitMover.state == UnitMover.UnitMoverState.Attack)
		{
			syncPosition = true;
			unitMover.tr.rotation = netUnitRotation;
		}
		else
		{
			syncPosition = false;
		}
		unitMover.playAnimationByState();
		lastNetState = unitMover.state;
	}

	[RPC]
	public virtual void setUnitPropertiesRPC(int roadId, float speed, float sightRange, float minAttackRange, float maxAttackRange, float acceleration, float angularSpeed, float currentSpeed, float lifes, float lifesMax)
	{
		this.currentSpeed = currentSpeed;
		unitMover.applyPropertiesRPC(roadId, speed, sightRange, minAttackRange, maxAttackRange, acceleration, angularSpeed, lifes, lifesMax);
	}
}
