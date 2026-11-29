using System;
using System.Collections;
using Boo.Lang.Runtime;
using CompilerGenerated;
using MEService;
using UnityEngine;

[Serializable]
public class Trebuchet : NS
{
	public int playerId;

	public Transform bulletPoint;

	public Animation objectAnimation;

	[NonSerialized]
	private static string bullet = "TrebuchetBullet";

	[NonSerialized]
	private static string bulletAim = "TrebuchetAim";

	[NonSerialized]
	private static string bulletEffect = "TrebuchetEffect";

	public float damage;

	public float destroyRadius;

	public float destroyTime;

	public bool animated;

	private int trebuchetSlotIndex;

	private float _destroyRadius;

	private float _damage;

	private float _speed;

	private bool initSkeletons;

	public Vector3 targetVector;

	public BuildingMain buildingMain;

	private GameObject[] eff;

	private GameObject[] aim;

	private bool inited;

	private Bullet[] bulletInstance;

	private int bulletCount;

	private int currentCount;

	private Transform barsPanel;

	private bool ready;

	public Trebuchet()
	{
		animated = true;
		targetVector = Vector3.zero;
		bulletCount = 1;
		ready = true;
	}

	public static void onInitUser(int slotId)
	{
		int num = 0;
		num = 1;
		Service.SetInitValue("Trebuchet.bullets." + num, (uint)slotId, PlayerPrefsExt.GetInt("Trebuchet.bullets." + num, 0));
		num = 2;
		Service.SetInitValue("Trebuchet.bullets." + num, (uint)slotId, PlayerPrefsExt.GetInt("Trebuchet.bullets." + num, 0));
	}

	public static void onRegisterUser(MEService.WWW.ResponseState state, User user)
	{
		if (state == MEService.WWW.ResponseState.Success)
		{
			MainLoader.updateUserResources();
		}
		if (state == MEService.WWW.ResponseState.Success || state == MEService.WWW.ResponseState.OfflineMode)
		{
			int num = 0;
			num = 1;
			PlayerPrefsExt.SetIntSecure("Trebuchet.bullets." + num, (int)Service.user.properties.getValue("Trebuchet.bullets." + num));
			num = 2;
			PlayerPrefsExt.SetIntSecure("Trebuchet.bullets." + num, (int)Service.user.properties.getValue("Trebuchet.bullets." + num));
		}
	}

	public static void addBullets(int bulletIndex, int value)
	{
		if (value != 0 && bulletIndex > 1)
		{
			Service.user.properties.addValue("Trebuchet.bullets." + bulletIndex, value);
			PlayerPrefsExt.SetIntSecure("Trebuchet.bullets." + bulletIndex, PlayerPrefsExt.GetIntSecure("Trebuchet.bullets." + bulletIndex, 0) + value);
			Service.RegisterUser(onRegisterUser);
		}
	}

	public static bool subBullet(int bulletIndex)
	{
		int result;
		if (bulletIndex == 1)
		{
			result = 1;
		}
		else if (bulletIndex > 1 && PlayerPrefsExt.GetIntSecure("Trebuchet.bullets." + bulletIndex, 0) > 0)
		{
			Service.user.properties.subValue("Trebuchet.bullets." + bulletIndex, 1);
			PlayerPrefsExt.SetIntSecure("Trebuchet.bullets." + bulletIndex, PlayerPrefsExt.GetIntSecure("Trebuchet.bullets." + bulletIndex, 0) - 1);
			result = 1;
		}
		else
		{
			result = 0;
		}
		return (byte)result != 0;
	}

	public static bool isBullet(int bulletIndex)
	{
		return bulletIndex == 1 || ((bulletIndex > 1 && PlayerPrefsExt.GetIntSecure("Trebuchet.bullets." + bulletIndex, 0) > 0) ? true : false);
	}

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnLateLoad += OnLateLoad;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnLateLoad -= OnLateLoad;
	}

	public virtual void OnLateLoad()
	{
		if (playerId != 0)
		{
			init();
		}
	}

	public virtual void initUnit()
	{
		if (barsPanel == null)
		{
			barsPanel = App.barsPanel;
		}
	}

	public virtual void init()
	{
		if (!inited && (bool)bulletPoint && !string.IsNullOrEmpty(bullet))
		{
			if (barsPanel == null)
			{
				barsPanel = App.barsPanel;
			}
			inited = true;
		}
	}

	private string getBulletString(int index)
	{
		return (!animated) ? (bullet + "1") : (index switch
		{
			2 => bullet + "2", 
			3 => bullet + "3", 
			_ => bullet + "1", 
		});
	}

	private float getBulletSpeed(int index)
	{
		return 50f;
	}

	public virtual void reload()
	{
		bulletInstance = new Bullet[bulletCount];
		aim = new GameObject[bulletCount];
		eff = new GameObject[bulletCount];
		reset();
		GameObject gameObject = null;
		string text = null;
		for (int i = 0; i < bulletCount; i++)
		{
			text = getBulletString(trebuchetSlotIndex);
			gameObject = UnitsPull.Instantiate("bullet" + text, "Prefabs/Bullets/" + text);
			gameObject.transform.position = bulletPoint.position;
			gameObject.transform.rotation = bulletPoint.rotation;
			gameObject.transform.parent = bulletPoint;
			gameObject.transform.localPosition = Vector3.zero;
			bulletInstance[i] = ((Bullet)gameObject.GetComponent(typeof(Bullet))) as Bullet;
			bulletInstance[i].Reset(text);
			bulletInstance[i].speed = _speed;
			bulletInstance[i].destroyTime = destroyTime;
			bulletInstance[i].initUnit = initSkeletons;
			bulletInstance[i].buildingMain = buildingMain;
			if (!NetworkSolutionMain.isMe(playerId))
			{
				bulletInstance[i].isFake = true;
			}
		}
		gameObject = null;
		if (animated)
		{
			objectAnimation.transform.LookAt(targetVector);
			float x = 0f;
			Vector3 localEulerAngles = objectAnimation.transform.localEulerAngles;
			float num = (localEulerAngles.x = x);
			Vector3 vector = (objectAnimation.transform.localEulerAngles = localEulerAngles);
			float y = objectAnimation.transform.localEulerAngles.y + 90f;
			Vector3 localEulerAngles2 = objectAnimation.transform.localEulerAngles;
			float num2 = (localEulerAngles2.y = y);
			Vector3 vector3 = (objectAnimation.transform.localEulerAngles = localEulerAngles2);
			float z = 0f;
			Vector3 localEulerAngles3 = objectAnimation.transform.localEulerAngles;
			float num3 = (localEulerAngles3.z = z);
			Vector3 vector5 = (objectAnimation.transform.localEulerAngles = localEulerAngles3);
		}
	}

	public virtual void hit()
	{
		StopAllCoroutines();
		for (int i = 0; i < bulletInstance.Length; i++)
		{
			bulletInstance[i].init();
			Vector3 position = bulletInstance[i].fire(barsPanel, i, playerId, targetVector, _damage, _destroyRadius, new FwwBooCallable(new __Trebuchet_hit_0024callable31_0024295_179__(OnHit)), bulletCount);
			if (Players.isBot(playerId) || !NetworkSolutionMain.isMe(playerId) || !animated)
			{
				aim[i] = null;
			}
			else
			{
				aim[i] = UnitsPull.Instantiate("bullet" + bulletAim, "Prefabs/Bullets/" + bulletAim);
				aim[i].transform.position = position;
				aim[i].transform.rotation = Quaternion.identity;
				aim[i].transform.parent = barsPanel;
				aim[i].transform.localEulerAngles = new Vector3(90f, 0f, 0f);
				aim[i].transform.localScale = new Vector3(_destroyRadius, _destroyRadius, 1f);
			}
			eff[i] = UnitsPull.Instantiate("bullet" + bulletEffect, "Prefabs/Bullets/" + bulletEffect);
			int j = 0;
			Component[] componentsInChildren = eff[i].GetComponentsInChildren(typeof(UITweener));
			for (int length = componentsInChildren.Length; j < length; j++)
			{
				((UITweener)componentsInChildren[j]).Reset();
			}
			eff[i].transform.position = position;
			eff[i].transform.rotation = Quaternion.identity;
			eff[i].transform.parent = barsPanel;
			eff[i].transform.localEulerAngles = new Vector3(90f, 0f, 0f);
			eff[i].transform.localScale = new Vector3(_destroyRadius, _destroyRadius, 1f);
			if (aim[i] != null)
			{
				UnityEngine.Object.Destroy(((UIPanel)aim[i].GetComponent(typeof(UIPanel))) as UIPanel);
			}
			UnityEngine.Object.Destroy(((UIPanel)eff[i].GetComponent(typeof(UIPanel))) as UIPanel);
			if (!animated)
			{
				UnitsPull.Destroy("bullet" + bulletEffect, eff[i], 20f);
			}
		}
	}

	public virtual void unitFire(Vector3 target, int count, float damage)
	{
		trebuchetSlotIndex = 2;
		initSkeletons = false;
		currentCount = 0;
		bulletCount = count;
		targetVector = target;
		_destroyRadius = Skills.getValue(playerId, "trebuchet.fire.destroyRadius", destroyRadius, SkillType.Plus) / 2f;
		_damage = damage;
		_speed = Skills.getValue(playerId, "trebuchet.fire.speed", getBulletSpeed(trebuchetSlotIndex), SkillType.Plus);
	}

	public virtual void fire(int trebuchetSlotIndex)
	{
		this.trebuchetSlotIndex = trebuchetSlotIndex;
		if (!inited)
		{
			return;
		}
		ready = false;
		bool flag = false;
		if (Players.isBot(playerId))
		{
			flag = true;
		}
		else if (subBullet(this.trebuchetSlotIndex))
		{
			flag = true;
		}
		if (flag)
		{
			currentCount = 0;
			bulletCount = 1;
			int num = 1;
			initSkeletons = false;
			if (this.trebuchetSlotIndex == 2)
			{
				bulletCount = 10;
				num = 2;
			}
			if (this.trebuchetSlotIndex == 3)
			{
				bulletCount = 5;
				num = 2;
				initSkeletons = true;
			}
			_destroyRadius = Skills.getValue(playerId, "trebuchet.fire.destroyRadius", destroyRadius, SkillType.Plus) / (float)num;
			_damage = Skills.getValue(playerId, "trebuchet.fire.damage", damage, SkillType.Plus);
			_speed = Skills.getValue(playerId, "trebuchet.fire.speed", getBulletSpeed(this.trebuchetSlotIndex), SkillType.Plus);
			NSView.RPC(this as MonoBehaviour, new __Trebuchet_fire_0024callable16_0024408_69__(TrebuchetFire).Method, NSTargets.All, targetVector, initSkeletons, this.trebuchetSlotIndex, bulletCount, currentCount, _destroyRadius, _damage, _speed);
		}
	}

	[RPC]
	public virtual void TrebuchetFire(Vector3 targetVector, bool initSkeletons, int trebuchetSlotIndex, int bulletCount, int currentCount, float _destroyRadius, float _damage, float _speed)
	{
		this.targetVector = targetVector;
		this.initSkeletons = initSkeletons;
		this.bulletCount = bulletCount;
		this.currentCount = currentCount;
		this._destroyRadius = _destroyRadius;
		this._damage = _damage;
		this._speed = _speed;
		this.trebuchetSlotIndex = trebuchetSlotIndex;
		if (animated)
		{
			objectAnimation.Play();
			return;
		}
		reload();
		hit();
	}

	public virtual void reset()
	{
		UITweener uITweener = null;
		for (int i = 0; i < bulletInstance.Length; i++)
		{
			if (eff[i] == null)
			{
				continue;
			}
			IEnumerator enumerator = eff[i].GetComponentsInChildren(typeof(UITweener), includeInactive: true).GetEnumerator();
			while (enumerator.MoveNext())
			{
				object obj = enumerator.Current;
				if (!(obj is UITweener))
				{
					obj = RuntimeServices.Coerce(obj, typeof(UITweener));
				}
				uITweener = (UITweener)obj;
				uITweener.enabled = true;
				uITweener.Reset();
			}
		}
	}

	public virtual void OnHit(int index, Vector3 point)
	{
		if (this == null || gameObject == null)
		{
			return;
		}
		if (eff[index] != null)
		{
			(((SFXEvent)eff[index].GetComponent(typeof(SFXEvent))) as SFXEvent).OnManual();
			int i = 0;
			Component[] componentsInChildren = eff[index].GetComponentsInChildren(typeof(UITweener), includeInactive: true);
			for (int length = componentsInChildren.Length; i < length; i++)
			{
				((UITweener)componentsInChildren[i]).enabled = true;
				((UITweener)componentsInChildren[i]).Play(forward: true);
			}
			int j = 0;
			Component[] componentsInChildren2 = eff[index].GetComponentsInChildren(typeof(ParticleSystem), includeInactive: true);
			for (int length2 = componentsInChildren2.Length; j < length2; j++)
			{
				((ParticleSystem)componentsInChildren2[j]).Play();
			}
		}
		if (aim[index] != null)
		{
			UnitsPull.Destroy("bullet" + bulletAim, aim[index]);
		}
		if (eff[index] != null)
		{
			UnitsPull.Destroy("bullet" + bulletEffect, eff[index], 5f);
		}
		currentCount++;
		if (currentCount == bulletCount)
		{
			ready = true;
		}
	}
}
