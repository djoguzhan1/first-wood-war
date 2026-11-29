using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using UnityEngine;

[Serializable]
public class Bullet : MonoBehaviourExt
{
	[Serializable]
	public enum OnCollision
	{
		Parent,
		Destroy
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024castUnitYield_00241682 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal Vector3 _0024pos_00241683;

			internal Bullet _0024self__00241684;

			public _0024(Vector3 pos, Bullet self_)
			{
				_0024pos_00241683 = pos;
				_0024self__00241684 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (Yield(2, new WaitForSeconds(1f)) ? 1 : 0);
					break;
				case 2:
					_0024self__00241684.buildingMain.unitCast(_0024pos_00241683, _0024self__00241684.unitObject);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal Vector3 _0024pos_00241685;

		internal Bullet _0024self__00241686;

		public _0024castUnitYield_00241682(Vector3 pos, Bullet self_)
		{
			_0024pos_00241685 = pos;
			_0024self__00241686 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024pos_00241685, _0024self__00241686);
		}
	}

	public string bulletKey;

	public bool isFake;

	private bool bulletWithoutPhisics;

	private Transform attackTarget;

	public BuildingMain buildingMain;

	public bool initUnit;

	public StorageUnit unitObject;

	public Transform @object;

	public Vector3 startPosition;

	public Vector3 endPosition;

	public OnCollision onCollision;

	public bool fireOnStart;

	public float shortDistance;

	public float destroyTime;

	public float destroyRadius;

	public float speed;

	private float fullTime;

	private float stepTime;

	public AnimationCurve curve;

	private Vector3 direction;

	private Vector3 backwardDirection;

	private bool fired;

	private bool started;

	private int playerId;

	private NetworkSolutionViewID hitOwner;

	private float distance;

	private StorageUnit branchLevel;

	private float damage;

	private float delimiter;

	private LayerMask mask;

	private GameObject rotPoint;

	private float currentAngle;

	private Quaternion startRotation;

	private Vector3 startLocalPosition;

	private Vector3 startEuler;

	private ICallable OnHitEvent;

	private int index;

	private float speedRay;

	private string spec;

	private float specValue;

	public Bullet()
	{
		bulletKey = string.Empty;
		onCollision = OnCollision.Destroy;
		fireOnStart = true;
		shortDistance = 10f;
		destroyTime = 12f;
		speed = 1f;
		delimiter = 1f;
		spec = string.Empty;
	}

	public virtual bool inited()
	{
		return started;
	}

	public virtual void init()
	{
		if (!fired && (bool)this && (bool)transform)
		{
			fired = true;
		}
	}

	private void destroy(float timed)
	{
		transform.parent = null;
		if (rotPoint != null && rotPoint.gameObject != null)
		{
			UnityEngine.Object.Destroy(rotPoint.gameObject, timed);
		}
		transform.position = Misc.Vector3Max;
		gameObject.tag = string.Empty;
		if (!(timed > 2f))
		{
			timed = 2f;
		}
		Invoke("destroyYield", timed);
	}

	public virtual void destroyYield()
	{
		UnitsPull.Destroy("bullet" + bulletKey, gameObject);
	}

	public virtual void Reset(string bulletKey)
	{
		StopAllCoroutines();
		gameObject.SetActive(value: true);
		fired = false;
		started = false;
		currentAngle = 0f;
		stepTime = 0f;
		fullTime = 0f;
		bulletWithoutPhisics = false;
		attackTarget = null;
		isFake = false;
		buildingMain = null;
		this.bulletKey = bulletKey;
		spec = string.Empty;
		specValue = 0f;
		OnHitEvent = null;
		index = 0;
		speedRay = 0f;
		hitOwner = null;
		branchLevel = null;
		if (fireOnStart)
		{
			init();
		}
	}

	public virtual bool checkCollision()
	{
		RaycastHit hitInfo = default(RaycastHit);
		int result;
		if (destroyRadius == 0f)
		{
			if (Physics.Raycast(transform.position, transform.forward, out hitInfo, speedRay, mask))
			{
				onCollide(hitInfo.transform);
				result = 1;
			}
			else
			{
				float num = Vector3.Distance(startPosition, transform.position);
				if (!Physics.Raycast(startPosition, transform.position - startPosition, out hitInfo, num, mask))
				{
					goto IL_00dd;
				}
				onCollide(hitInfo.transform);
				result = 1;
			}
		}
		else
		{
			if (currentAngle <= 180f)
			{
				goto IL_00dd;
			}
			onCollide(null);
			result = 1;
		}
		goto IL_00de;
		IL_00dd:
		result = 0;
		goto IL_00de;
		IL_00de:
		return (byte)result != 0;
	}

	public virtual void onCollide(Transform collision)
	{
		if (!fired)
		{
			return;
		}
		bool flag = false;
		UnitMain unitMain = null;
		BuildingMain buildingMain = null;
		UnitInstance unitInstance = null;
		bool uInstWas = false;
		if (!(destroyRadius <= 0f))
		{
			if (OnHitEvent != null)
			{
				OnHitEvent.Call(new object[2] { index, endPosition });
				App.mainCameraMovement.shakeCamera(0.1f, 0.5f);
			}
			started = false;
			fired = false;
			Collider[] array = Physics.OverlapSphere(transform.position, destroyRadius, mask);
			if (array != null && array.Length > 0)
			{
				int i = 0;
				Collider[] array2 = array;
				for (int length = array2.Length; i < length; i++)
				{
					uInstWas = hitObject(array2[i].transform, uInstWas);
				}
			}
			int j = 0;
			Component[] componentsInChildren = GetComponentsInChildren(typeof(ParticleSystem));
			for (int length2 = componentsInChildren.Length; j < length2; j++)
			{
				((ParticleSystem)componentsInChildren[j]).Stop();
			}
			if (this.buildingMain != null && initUnit && !isFake)
			{
				NavMeshHit hit = default(NavMeshHit);
				if (NavMesh.SamplePosition(endPosition, out hit, 2f, -1))
				{
					StartCoroutine(castUnitYield(hit.position));
				}
			}
			float y = -500f;
			Vector3 position = transform.position;
			float num = (position.y = y);
			Vector3 vector = (transform.position = position);
			destroy(8f);
		}
		else
		{
			if (collision != null)
			{
				hitObject(collision, uInstWas: false);
			}
			onHit(collision);
		}
	}

	private IEnumerator castUnitYield(Vector3 pos)
	{
		return new _0024castUnitYield_00241682(pos, this).GetEnumerator();
	}

	private void onHit(Transform collision)
	{
		started = false;
		fired = false;
		if ((bool)rotPoint)
		{
			rotPoint.transform.Rotate(0.3f, 0f, 0f);
		}
		if (onCollision == OnCollision.Parent)
		{
			if (collision != null)
			{
				transform.parent = collision.transform;
			}
			destroy(10f);
		}
		if (onCollision == OnCollision.Destroy)
		{
			destroy(2f);
		}
	}

	private bool hitObject(Transform obj, bool uInstWas)
	{
		UnitInstance unitInstance = null;
		int result;
		if (obj == null)
		{
			result = 0;
		}
		else if (isFake)
		{
			result = 0;
		}
		else
		{
			unitInstance = ((UnitInstance)obj.GetComponent(typeof(UnitInstance))) as UnitInstance;
			if (unitInstance != null)
			{
				if (unitInstance.getPlayerIdUnitMain != null && playerId != unitInstance.getOwner())
				{
					unitInstance.getPlayerIdUnitMain.hit(hitOwner, null, damage, spec, specValue);
				}
				if (unitInstance.getPlayerIdBuildingMain != null && playerId != unitInstance.getOwner() && !uInstWas)
				{
					uInstWas = true;
					unitInstance.getPlayerIdBuildingMain.hit(hitOwner, null, damage / delimiter, spec, specValue);
				}
			}
			if (Tutorial.instance != null)
			{
				TutorialTrigger tutorialTrigger = ((TutorialTrigger)obj.GetComponent(typeof(TutorialTrigger))) as TutorialTrigger;
				if ((bool)tutorialTrigger)
				{
					tutorialTrigger.hit();
				}
			}
			result = (uInstWas ? 1 : 0);
		}
		return (byte)result != 0;
	}

	public virtual void Update()
	{
		if (!fired || !started || App.isPaused())
		{
			return;
		}
		if (!(stepTime < 1f) && !(distance < shortDistance))
		{
			onCollide(null);
			return;
		}
		if (!(shortDistance <= 0f) && !(distance >= shortDistance))
		{
			float num = distance / speed;
			currentAngle += Time.deltaTime / num;
			rotPoint.transform.position = Vector3.Lerp(startPosition, endPosition, currentAngle);
			if (!bulletWithoutPhisics && !checkCollision() && !(currentAngle < 1f))
			{
				onHit(null);
			}
			return;
		}
		if (@object == null)
		{
			@object = ((Transform)GetComponentInChildren(typeof(Transform))) as Transform;
		}
		if (@object != null)
		{
			stepTime += Time.deltaTime / fullTime;
			Vector3 to = startEuler;
			to.x += 180f;
			Vector3 euler = Vector3.Lerp(startEuler, to, stepTime);
			currentAngle = euler.x - startEuler.x;
			if (!(currentAngle <= 360f))
			{
				currentAngle -= 360f;
			}
			rotPoint.transform.localRotation = Quaternion.Euler(euler);
			float num2 = curve.Evaluate(currentAngle / 180f);
			float y = 0f - num2 * distance;
			Vector3 localPosition = @object.localPosition;
			float num3 = (localPosition.y = y);
			Vector3 vector = (@object.localPosition = localPosition);
			@object.LookAt(endPosition);
			float x = @object.localRotation.x + startRotation.x;
			Quaternion localRotation = @object.localRotation;
			float num4 = (localRotation.x = x);
			Quaternion quaternion = (@object.localRotation = localRotation);
			float y2 = @object.localRotation.y + startRotation.y;
			Quaternion localRotation2 = @object.localRotation;
			float num5 = (localRotation2.y = y2);
			Quaternion quaternion3 = (@object.localRotation = localRotation2);
			float z = @object.localRotation.z + startRotation.z;
			Quaternion localRotation3 = @object.localRotation;
			float num6 = (localRotation3.z = z);
			Quaternion quaternion5 = (@object.localRotation = localRotation3);
		}
		checkCollision();
	}

	private void hitByTime()
	{
		hitObject(attackTarget, uInstWas: false);
		onHit(attackTarget);
	}

	public virtual Vector3 fire(Transform barsPanel, int index, int playerId, Vector3 target, float damage, float destroyRadius, ICallable OnHitEvent, int count)
	{
		Vector3 result;
		if (App.godMode != App.GodMode.All && (bool)this && (bool)transform)
		{
			delimiter = 3f;
			this.index = index;
			if ((bool)CameraEffect.current)
			{
				StartCoroutine_Auto(CameraEffect.current.play(transform, CameraEffectList.FollowObjectBehind, CameraEffectStartEnd.StartEnd));
			}
			this.playerId = playerId;
			this.damage = damage;
			speedRay = 1f;
			if (count > 1)
			{
				target = Misc.randomVector3(target, 5f);
			}
			target += new Vector3(0f, 0.5f, 0f);
			startPosition = transform.position;
			endPosition = target;
			distance = Vector3.Distance(startPosition, endPosition);
			mask = Players.getEnemiesLayerMask(playerId);
			rotPoint = new GameObject("TrebuchetRotationPoint");
			if (barsPanel != null)
			{
				rotPoint.layer = barsPanel.gameObject.layer;
			}
			rotPoint.transform.parent = null;
			rotPoint.transform.position = (startPosition + endPosition) / 2f;
			rotPoint.transform.LookAt(target);
			startEuler = rotPoint.transform.localEulerAngles;
			transform.parent = rotPoint.transform;
			Vector3 zero = Vector3.zero;
			Quaternion rotation = transform.rotation;
			Vector3 vector = (rotation.eulerAngles = zero);
			Quaternion quaternion = (transform.rotation = rotation);
			Vector3 vector3 = new Vector3(-90f, 0f, 0f);
			Quaternion localRotation = transform.localRotation;
			Vector3 vector4 = (localRotation.eulerAngles = vector3);
			Quaternion quaternion3 = (transform.localRotation = localRotation);
			startLocalPosition = transform.localPosition;
			fullTime = (float)System.Math.PI * (distance / 2f) / speed;
			this.destroyRadius = destroyRadius / 2f;
			this.OnHitEvent = OnHitEvent;
			if (destroyTime != 0f)
			{
				destroy(destroyTime);
			}
			started = true;
			result = target;
		}
		else
		{
			Vector3 vector6 = default(Vector3);
			result = vector6;
		}
		return result;
	}

	public virtual void fire(int playerId, NetworkSolutionViewID hitOwner, Vector3 target, StorageUnit branchLevel, float damage, string spec, float specValue, bool bulletWithoutPhisics, Transform attackTarget)
	{
		if ((bool)this && (bool)transform)
		{
			delimiter = 1f;
			this.spec = spec;
			this.specValue = specValue;
			this.hitOwner = hitOwner;
			this.playerId = playerId;
			this.branchLevel = branchLevel;
			this.damage = damage;
			speedRay = 1f;
			target += new Vector3(0f, 0.5f, 0f);
			startPosition = transform.position;
			endPosition = target;
			distance = Vector3.Distance(startPosition, endPosition);
			mask = Players.getEnemiesLayerMask(playerId);
			direction = (endPosition - startPosition).normalized;
			backwardDirection = -(endPosition - startPosition).normalized;
			rotPoint = new GameObject("BulletRotationPoint");
			if ((bool)@object)
			{
				startRotation = @object.localRotation;
			}
			if (!(distance >= shortDistance))
			{
				rotPoint.transform.position = startPosition;
				rotPoint.transform.LookAt(target);
				int num = 0;
				Vector3 eulerAngles = rotPoint.transform.eulerAngles;
				float num2 = (eulerAngles.x = num);
				Vector3 vector = (rotPoint.transform.eulerAngles = eulerAngles);
				transform.parent = rotPoint.transform;
				Vector3 zero = Vector3.zero;
				Quaternion rotation = transform.rotation;
				Vector3 vector3 = (rotation.eulerAngles = zero);
				Quaternion quaternion = (transform.rotation = rotation);
				Vector3 zero2 = Vector3.zero;
				Quaternion localRotation = transform.localRotation;
				Vector3 vector5 = (localRotation.eulerAngles = zero2);
				Quaternion quaternion3 = (transform.localRotation = localRotation);
				transform.LookAt(target);
			}
			else
			{
				rotPoint.transform.position = (startPosition + endPosition) / 2f;
				rotPoint.transform.LookAt(target);
				startEuler = rotPoint.transform.localEulerAngles;
				transform.parent = rotPoint.transform;
				Vector3 zero3 = Vector3.zero;
				Quaternion rotation2 = transform.rotation;
				Vector3 vector7 = (rotation2.eulerAngles = zero3);
				Quaternion quaternion5 = (transform.rotation = rotation2);
				Vector3 vector9 = new Vector3(-90f, 0f, 0f);
				Quaternion localRotation2 = transform.localRotation;
				Vector3 vector10 = (localRotation2.eulerAngles = vector9);
				Quaternion quaternion7 = (transform.localRotation = localRotation2);
			}
			fullTime = (float)System.Math.PI * (distance / 2f) / speed;
			startLocalPosition = transform.localPosition;
			if (destroyTime != 0f)
			{
				destroy(destroyTime);
			}
			this.bulletWithoutPhisics = bulletWithoutPhisics;
			this.attackTarget = attackTarget;
			if (this.bulletWithoutPhisics)
			{
				Invoke("hitByTime", distance / speed);
			}
			started = true;
		}
	}
}
