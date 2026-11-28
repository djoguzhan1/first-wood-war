using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using CompilerGenerated;
using UnityEngine;

[Serializable]
public class UnitMover : MonoBehaviourExt
{
	[Serializable]
	public class UnitMoverProperties
	{
		public float colliderHeight;

		public float colliderRadius;

		public int roadId;

		public float speed;

		public float acceleration;

		public float angularSpeed;

		public string[] idleAnimations;

		public string[] movingAnimations;

		public string[] attackAnimations;

		public float idleAnimationsSpeed;

		public float movingAnimationsSpeed;

		public float attackAnimationsSpeed;

		private float _sightRange;

		private float _sightRangeSqr;

		private float _attackMinRange;

		private float _attackMinRangeSqr;

		private float _attackRange;

		private float _attackRangeSqr;

		public override float sightRange
		{
			get
			{
				return _sightRange;
			}
			set
			{
				float num = (_sightRange = value);
				_sightRangeSqr = num * num;
			}
		}

		public override float sightRangeSqr => _sightRangeSqr;

		public override float attackMinRange
		{
			get
			{
				return _attackMinRange;
			}
			set
			{
				float num = (_attackMinRange = value);
				_attackMinRangeSqr = num * num;
			}
		}

		public override float attackMinRangeSqr => _attackMinRangeSqr;

		public override float attackRange
		{
			get
			{
				return _attackRange;
			}
			set
			{
				float num = (_attackRange = value);
				_attackRangeSqr = num * num;
			}
		}

		public override float attackRangeSqr => _attackRangeSqr;

		public UnitMoverProperties()
		{
			colliderHeight = 6f;
			colliderRadius = 2f;
			idleAnimationsSpeed = 5f;
			movingAnimationsSpeed = 6f;
			attackAnimationsSpeed = 4f;
		}
	}

	[Serializable]
	public class UnitMoverTargets
	{
		private Transform _target;

		private UnitInstance _uInst;

		private UnitMover unitMover;

		private float _distance;

		private Transform oldTarget;

		public override float distance
		{
			get
			{
				calcDistance();
				return _distance;
			}
		}

		public override UnitInstance unitInstance => _uInst;

		public override Transform attackTarget
		{
			get
			{
				return _target;
			}
			set
			{
				bool flag = false;
				if (value == oldTarget)
				{
					flag = true;
				}
				if (!flag)
				{
					_target = value;
					oldTarget = value;
				}
				if (value != null)
				{
					if (!flag)
					{
						_uInst = ((UnitInstance)value.GetComponent(typeof(UnitInstance))) as UnitInstance;
					}
					calcDistance();
				}
				else
				{
					_uInst = null;
				}
				if (value == null && unitMover != null)
				{
					unitMover.search.targetBuilding = false;
					unitMover.search.targetNotPrior = false;
				}
			}
		}

		public virtual void start(UnitMover unitMover)
		{
			this.unitMover = unitMover;
		}

		private void calcDistance()
		{
			_distance = Misc.Vector3Distance(_target.position, unitMover.tr.position);
		}
	}

	[Serializable]
	public class UnitMoverSearch
	{
		public Vector3[] path;

		public Vector3[] pathNext;

		public bool pathFound;

		private bool pathSearching;

		private int pathIndex;

		public bool reverse;

		public bool withoutOffset;

		public PathPoint currentPathPoint;

		private Transform _currentPoint;

		private Transform lastPoint;

		private UnitMover unitMover;

		private float _minDistanceToPoint;

		public float minDistanceToPoint;

		private bool wasAttackTarget;

		public bool targetNotPrior;

		public bool targetBuilding;

		public bool targetFreezed;

		public Vector3 randomOffset;

		private bool lastWasAttack;

		private bool setNearestPointBool;

		public override Transform currentPoint
		{
			get
			{
				return _currentPoint;
			}
			set
			{
				_currentPoint = value;
				if (value != null)
				{
					currentPathPoint = ((PathPoint)_currentPoint.GetComponent(typeof(PathPoint))) as PathPoint;
				}
				else
				{
					currentPathPoint = null;
				}
			}
		}

		public UnitMoverSearch()
		{
			minDistanceToPoint = 5f;
		}

		public virtual void start(UnitMover unitMover)
		{
			pathFound = true;
			wasAttackTarget = false;
			targetNotPrior = false;
			targetBuilding = false;
			targetFreezed = false;
			pathSearching = false;
			pathIndex = 0;
			withoutOffset = false;
			this.unitMover = unitMover;
			_minDistanceToPoint = minDistanceToPoint * minDistanceToPoint;
			reverse = unitMover.main.getReverse();
			currentPoint = PathPoints.getNearestPoint(this.unitMover.tr.position, reverse);
		}

		public virtual Vector3 getPathPoint(UnitMover unitMover)
		{
			Vector3 result;
			if (this.unitMover.pathfindingType == PathfindingType.Native)
			{
				pathFound = true;
				if (!currentPoint)
				{
					result = Vector3.zero;
				}
				else
				{
					Vector3 position = unitMover.tr.position;
					float num = Misc.Vector3DistanceXZ(position, currentPoint.position + ((!withoutOffset) ? this.unitMover.main.unit.offset : Vector3.zero) + randomOffset);
					if (!(num >= _minDistanceToPoint))
					{
						PathPoint pathPoint = currentPathPoint;
						if (pathPoint != null)
						{
							if (pathPoint.waitForGroup)
							{
								this.unitMover.orders.stop();
								this.unitMover.state = UnitMoverState.WaitForGroup;
							}
							if (pathPoint.needToReverse)
							{
								reverse = true;
							}
						}
						withoutOffset = false;
						Transform prevPointTr = lastPoint;
						lastPoint = currentPoint;
						int unitCost = 0;
						if (!RuntimeServices.EqualityOperator(this.unitMover.main.unit, null) && !RuntimeServices.EqualityOperator(this.unitMover.main.unit.cost, null))
						{
							unitCost = this.unitMover.main.unit.cost.wood;
						}
						currentPoint = PathPoints.getNextPoint(currentPoint, reverse, unitMover.props.roadId, this.unitMover.main.playerId, prevPointTr, unitCost, this.unitMover.main.unit.castleCount);
						randomOffset = Vector3.zero;
						if (currentPoint == null)
						{
							(unitMover.main as UnitCommon).lastHitOwnerId = 0;
							unitMover.main.destroy(withBonus: false);
							result = Vector3.zero;
							goto IL_04bd;
						}
						randomOffset = new Vector3(0f + UnityEngine.Random.Range(-3f, 3f), 0f, 0f + UnityEngine.Random.Range(-3f, 3f));
						NavMeshHit hit = default(NavMeshHit);
						if (NavMesh.SamplePosition(currentPoint.position + randomOffset, out hit, 6f, -1))
						{
							randomOffset = hit.position - currentPoint.position;
						}
						else
						{
							randomOffset = Vector3.zero;
						}
						if (pathPoint != null)
						{
							if (!string.IsNullOrEmpty(pathPoint.setUnitTag) && !RuntimeServices.EqualityOperator(this.unitMover.main.mainObject, null) && this.unitMover.main.mainObject.Length > 0)
							{
								this.unitMover.main.mainObject[0].gameObject.tag = pathPoint.setUnitTag;
							}
							if (pathPoint.refreshReverse)
							{
								reverse = pathPoint.reverse;
							}
							if (pathPoint.switchTeleport)
							{
								this.unitMover.teleport(switcher: true);
							}
						}
					}
					result = currentPoint.position;
				}
			}
			else if (pathIndex + 1 > path.Length)
			{
				pathFound = false;
				result = Vector3.zero;
			}
			else
			{
				Vector3 position = default(Vector3);
				if (!(Misc.Vector3DistanceXZ(position, path[pathIndex]) >= _minDistanceToPoint))
				{
					pathIndex++;
					if (pathIndex > path.Length - 1)
					{
						currentPoint = PathPoints.getNextPoint(currentPoint, reverse, unitMover.props.roadId, this.unitMover.main.playerId, lastPoint, this.unitMover.main.unit.cost.wood, this.unitMover.main.unit.castleCount);
						lastPoint = currentPoint;
						unitMover.movement.setSecondsToWait(PathPoints.getPointWaitTime(currentPoint));
						if (pathNext.Length <= 0)
						{
							pathFound = false;
							result = Vector3.zero;
							goto IL_04bd;
						}
						this.unitMover.orders.stop();
						this.unitMover.state = UnitMoverState.WaitForGroup;
						pathIndex = 0;
						path = pathNext;
						Vector3 nextPoint = getNextPoint2();
						if (nextPoint == Vector3.zero)
						{
							pathNext = new Vector3[0];
						}
					}
				}
				result = path[pathIndex];
			}
			goto IL_04bd;
			IL_04bd:
			return result;
		}

		public virtual Vector3 getCurrentPoint(UnitMover unitMover)
		{
			return (pathIndex + 1 <= path.Length) ? path[pathIndex] : getPathPoint(unitMover);
		}

		public virtual void moveTarget(UnitMover unitMover)
		{
			if (this.unitMover.pathfindingType != PathfindingType.Native && !pathFound && !pathSearching)
			{
				pathFound = false;
				pathSearching = true;
				Vector3 nextPoint = getNextPoint();
			}
		}

		private Vector3 getNextPoint2()
		{
			Transform nextPoint = PathPoints.getNextPoint2(currentPoint, reverse, unitMover.props.roadId, unitMover.main.playerId);
			return (!nextPoint) ? Vector3.zero : (nextPoint.position + unitMover.main.unit.offset);
		}

		private Vector3 getNextPoint()
		{
			Transform nextPoint = PathPoints.getNextPoint(currentPoint, reverse, unitMover.props.roadId, unitMover.main.playerId, lastPoint, unitMover.main.unit.cost.wood, unitMover.main.unit.castleCount);
			lastPoint = currentPoint;
			return (!nextPoint) ? Vector3.zero : (nextPoint.position + unitMover.main.unit.offset);
		}

		public virtual Vector3 setTeleportPoint()
		{
			Transform transform = currentPoint;
			Transform nextPoint = currentPoint;
			Transform transform2 = currentPoint;
			int num = 0;
			num = 0;
			Vector3 result;
			while (true)
			{
				if (num < 1)
				{
					nextPoint = PathPoints.getNextPoint(calcWin: false, nextPoint, reverse, unitMover.props.roadId, unitMover.main.playerId, lastPoint, unitMover.main.unit.cost.wood, unitMover.main.unit.castleCount);
					if (nextPoint == null)
					{
						result = Vector3.zero;
						break;
					}
					num++;
					continue;
				}
				transform2 = nextPoint;
				num = 0;
				while (true)
				{
					if (num < 4)
					{
						transform2 = PathPoints.getNextPoint(calcWin: false, transform2, reverse, unitMover.props.roadId, unitMover.main.playerId, lastPoint, unitMover.main.unit.cost.wood, unitMover.main.unit.castleCount);
						if (transform2 == null)
						{
							result = Vector3.zero;
							break;
						}
						num++;
						continue;
					}
					currentPoint = nextPoint;
					result = nextPoint.position + unitMover.main.unit.offset;
					break;
				}
				break;
			}
			return result;
		}

		public virtual bool setNearestPoint()
		{
			int result;
			if (unitMover.main.worker)
			{
				result = 0;
			}
			else if (currentPathPoint != null)
			{
				if (currentPathPoint.neutral)
				{
					result = 0;
				}
				else
				{
					Transform nearestPoint = PathPoints.getNearestPoint(unitMover.tr.position, reverse);
					if (nearestPoint == null)
					{
						result = 0;
					}
					else
					{
						int unitCost = 0;
						if (!RuntimeServices.EqualityOperator(unitMover.main.unit, null) && !RuntimeServices.EqualityOperator(unitMover.main.unit.cost, null))
						{
							unitCost = unitMover.main.unit.cost.wood;
						}
						nearestPoint = PathPoints.getNextPoint(calcWin: false, nearestPoint, reverse, unitMover.props.roadId, unitMover.main.playerId, lastPoint, unitCost, unitMover.main.unit.castleCount);
						if (nearestPoint == null)
						{
							result = 0;
						}
						else
						{
							currentPoint = nearestPoint;
							result = 1;
						}
					}
				}
			}
			else
			{
				result = 0;
			}
			return (byte)result != 0;
		}

		public virtual void attackTarget(UnitMover unitMover)
		{
			Collider[] array = null;
			Collider collider = null;
			Transform transform = null;
			UnitInstance unitInstance = null;
			float num = 0f;
			float num2 = float.MaxValue;
			float num3 = 0f;
			num = ((!(unitMover.targets.attackTarget != null)) ? unitMover.props.sightRange : unitMover.props.attackRange);
			if (unitMover.targets.attackTarget == null)
			{
				unitMover.targets.attackTarget = null;
			}
			if (unitMover.targets.attackTarget != null && unitMover.targets.unitInstance.isDestroing())
			{
				unitMover.targets.attackTarget = null;
			}
			if (unitMover.targets.attackTarget == null || targetNotPrior || targetBuilding)
			{
				array = Physics.OverlapSphere(unitMover.tr.position, num, unitMover.enemyLayerMask);
				Transform transform2 = null;
				if (!RuntimeServices.EqualityOperator(array, null) && array.Length > 0)
				{
					IEnumerator enumerator = array.GetEnumerator();
					while (enumerator.MoveNext())
					{
						object obj = enumerator.Current;
						if (!(obj is Collider))
						{
							obj = RuntimeServices.Coerce(obj, typeof(Collider));
						}
						collider = (Collider)obj;
						transform = collider.transform;
						num3 = Misc.Vector3DistanceXZ(unitMover.tr.position, transform.position);
						if (!(transform != null) || num3 < unitMover.props.attackMinRangeSqr)
						{
							continue;
						}
						unitInstance = ((UnitInstance)transform.GetComponent(typeof(UnitInstance))) as UnitInstance;
						if (unitInstance != null && (unitMover.main.type != UnitMain.Type.Tower || RuntimeServices.EqualityOperator(unitInstance.getBuildingUnit(), null) || !unitInstance.getBuildingUnit().envNeutral) && (unitMover.main.type != UnitMain.Type.Unit || !unitInstance.isDestroing()) && (!unitInstance.isBuilding() || unitMover.main.type != UnitMain.Type.Tower) && ((targetBuilding && unitInstance.isBuilding() && num3 < num2) || (!targetBuilding && ((!(num3 >= num2) && !targetNotPrior && unitInstance.isPrior()) || (!(num3 >= num2) && targetNotPrior && !unitInstance.isPrior()) || (targetNotPrior && unitInstance.isPrior()) || (unitMover.targets.attackTarget == null && !unitInstance.isPrior())))) && unitInstance.getOwner() != 0 && unitInstance.getOwner() != unitMover.main.getOwner())
						{
							transform2 = transform;
							num2 = num3;
							targetNotPrior = false;
							if (unitInstance.isWorker())
							{
								targetNotPrior = true;
							}
							targetFreezed = false;
							if (unitInstance.isFreeze())
							{
								targetFreezed = true;
								targetNotPrior = true;
							}
							targetBuilding = false;
							if (unitInstance.isBuilding())
							{
								targetBuilding = true;
							}
						}
					}
					if (transform2 != null && transform2 != unitMover.targets.attackTarget)
					{
						setNearestPointBool = false;
						unitMover.targets.attackTarget = transform2;
						if (this.unitMover.main.type == UnitMain.Type.Unit)
						{
							unitMover.orders.move(unitMover);
							SpecialItemConfig teleport = UnitSpecial.getTeleport(unitMover.main.unit);
							if (teleport != null)
							{
								unitMover.teleport(switcher: false);
							}
						}
					}
				}
				if (transform2 == null && !setNearestPointBool)
				{
					setNearestPointBool = true;
					setNearestPoint();
				}
			}
			if (unitMover.targets.attackTarget != null)
			{
				if (!this.unitMover.main.worker)
				{
					if (this.unitMover.targets.unitInstance == null)
					{
						this.unitMover.targets.attackTarget = null;
						return;
					}
					if (this.unitMover.targets.unitInstance.getOwner() == 0 || this.unitMover.targets.unitInstance.getOwner() == this.unitMover.main.playerId)
					{
						this.unitMover.targets.attackTarget = null;
						return;
					}
					if (this.unitMover.targets.distance == 0f)
					{
						this.unitMover.targets.attackTarget = null;
						return;
					}
					if (!(this.unitMover.targets.distance >= this.unitMover.props.attackMinRangeSqr) && !(this.unitMover.props.attackMinRangeSqr <= 0f))
					{
						this.unitMover.targets.attackTarget = null;
						return;
					}
					if (!(this.unitMover.targets.distance <= this.unitMover.props.sightRangeSqr))
					{
						this.unitMover.targets.attackTarget = null;
						return;
					}
				}
				wasAttackTarget = true;
				if (!(this.unitMover.targets.distance <= this.unitMover.props.attackRangeSqr))
				{
					if (lastWasAttack)
					{
						this.unitMover.orders.stop();
						lastWasAttack = false;
					}
				}
				else
				{
					this.unitMover.orders.attack();
					lastWasAttack = true;
				}
			}
			else if (wasAttackTarget)
			{
				this.unitMover.hit();
				wasAttackTarget = false;
			}
		}
	}

	[Serializable]
	public class UnitMoverMovement
	{
		private int movementCountFrame;

		private int movementCountFrameMax;

		private Vector3 movementSavedPosition;

		private float waitForSecondsValue;

		private float waitForSeconds;

		private UnitMover unitMover;

		public UnitMoverMovement()
		{
			movementCountFrameMax = 30;
		}

		public virtual void start(UnitMover unitMover)
		{
			this.unitMover = unitMover;
			if (this.unitMover.pathfindingType == PathfindingType.Native)
			{
				this.unitMover.search.pathFound = true;
			}
			if (this.unitMover.movementType != UnitMoverMovementType.NavMeshAgent)
			{
				return;
			}
			if (this.unitMover.navMesh == null)
			{
				if ((NavMeshAgent)this.unitMover.gameObject.GetComponent(typeof(NavMeshAgent)) == null)
				{
					this.unitMover.gameObject.AddComponent(typeof(NavMeshAgent));
				}
				this.unitMover.navMesh = ((NavMeshAgent)this.unitMover.GetComponent(typeof(NavMeshAgent))) as NavMeshAgent;
			}
			this.unitMover.navMesh.enabled = true;
			this.unitMover.navMesh.ResetPath();
			this.unitMover.navMesh.stoppingDistance = 1f;
			this.unitMover.navMesh.autoBraking = false;
			this.unitMover.navMesh.autoRepath = false;
			this.unitMover.navMesh.autoTraverseOffMeshLink = false;
			this.unitMover.navMesh.obstacleAvoidanceType = ObstacleAvoidanceType.NoObstacleAvoidance;
		}

		public virtual void setSecondsToWait(float time)
		{
			waitForSecondsValue = 0f;
			waitForSeconds = time;
		}

		public virtual void stop()
		{
			if ((bool)unitMover.navMesh)
			{
				unitMover.navMesh.velocity = Vector3.zero;
				unitMover.navMesh.ResetPath();
				unitMover.navMesh.Stop(stopUpdates: true);
			}
			else if ((bool)unitMover.tr.rigidbody && !unitMover.tr.rigidbody.isKinematic)
			{
				int num = 0;
				Vector3 velocity = unitMover.tr.rigidbody.velocity;
				float num2 = (velocity.x = num);
				Vector3 vector = (unitMover.tr.rigidbody.velocity = velocity);
				int num3 = 0;
				Vector3 velocity2 = unitMover.tr.rigidbody.velocity;
				float num4 = (velocity2.z = num3);
				Vector3 vector3 = (unitMover.tr.rigidbody.velocity = velocity2);
			}
		}

		private void move(Vector3 target)
		{
			if (!(target == Vector3.zero) && unitMover.navMesh != null && unitMover.navMesh.enabled)
			{
				unitMover.orders.move(unitMover);
				if (unitMover.navMesh.pathStatus == NavMeshPathStatus.PathInvalid || unitMover.navMesh.pathStatus == NavMeshPathStatus.PathPartial)
				{
					unitMover.search.withoutOffset = true;
				}
				Vector3 vector = target + ((!unitMover.search.withoutOffset) ? unitMover.main.unit.offset : Vector3.zero) + unitMover.search.randomOffset;
				unitMover.navMesh.Resume();
				unitMover.navMesh.SetDestination(vector);
				if (unitMover.main.playerMain != null && !unitMover.main.unit.envNeutral && !unitMover.main.worker)
				{
					unitMover.main.playerMain.updateMinimapPoint(unitMover.tr.position);
				}
				unitMover.sendPosition(vector);
			}
		}

		public virtual void update()
		{
			if (unitMover.state == UnitMoverState.Manual || unitMover.main.worker)
			{
				return;
			}
			if (unitMover.targets.attackTarget != null)
			{
				if (unitMover.state == UnitMoverState.Attack)
				{
					if (!unitMover.main.fireAccordingAnimation)
					{
						unitMover.hit();
					}
					Quaternion quaternion = Quaternion.LookRotation(unitMover.targets.attackTarget.position - unitMover.tr.position);
					unitMover.tr.rotation = Quaternion.Euler(0f, quaternion.eulerAngles.y, 0f);
					unitMover.orders.attack();
				}
				else if (unitMover.movementType != UnitMoverMovementType.None)
				{
					unitMover.hit();
					move(unitMover.targets.attackTarget.position);
				}
			}
			else if (unitMover.search.pathFound && unitMover.movementType != UnitMoverMovementType.None)
			{
				move(unitMover.search.getPathPoint(unitMover));
			}
		}
	}

	[Serializable]
	public class UnitMoverOrders
	{
		public Vector3 manualPoint1;

		public Vector3 manualPoint2;

		public bool foundPoint;

		public bool returnToVillage;

		public Vector3 moveToPoint;

		public bool working;

		public WorkerTree currentWorkerTree;

		private Transform targetPoint;

		public UnitMover unitMover;

		private VillageMain villageMain;

		public virtual void start(UnitMover unitMover)
		{
			this.unitMover = unitMover;
			foundPoint = false;
			returnToVillage = false;
			manualPoint1 = Vector3.zero;
			manualPoint2 = Vector3.zero;
			working = false;
			if (currentWorkerTree != null)
			{
				currentWorkerTree.resetWorker();
			}
			currentWorkerTree = null;
			villageMain = null;
			targetPoint = null;
		}

		public virtual void lastStart()
		{
			if (villageMain != null)
			{
				moveToTree(villageMain);
			}
		}

		public virtual void moveToTreeOnStart(VillageMain villageMain)
		{
			this.villageMain = villageMain;
		}

		public virtual bool moveToTree(VillageMain villageMain)
		{
			int result;
			if (!NetworkSolutionMain.isMe(unitMover.main.playerId))
			{
				result = 0;
			}
			else if (working)
			{
				result = 1;
			}
			else if (!(villageMain == null))
			{
				currentWorkerTree = villageMain.getWorkerPoint(unitMover.main);
				if (currentWorkerTree != null)
				{
					currentWorkerTree.init(unitMover.main);
					result = 1;
				}
				else
				{
					stopWorker();
					result = 0;
				}
			}
			else
			{
				result = 0;
			}
			return (byte)result != 0;
		}

		public virtual void moveToTree(Transform target)
		{
			if (NetworkSolutionMain.isMe(unitMover.main.playerId))
			{
				manualPoint2 = target.position;
				moveToPoint = target.position;
				targetPoint = target;
				foundPoint = true;
				returnToVillage = false;
				if (unitMover.main.workerWeapon != null)
				{
					unitMover.main.workerWeapon.gameObject.SetActive(value: true);
				}
				if (unitMover.main.workerLog != null)
				{
					unitMover.main.workerLog.gameObject.SetActive(value: false);
				}
			}
		}

		public virtual void moveToVillage()
		{
			working = false;
			if (currentWorkerTree != null)
			{
				currentWorkerTree.resetWorker();
			}
			moveToPoint = manualPoint1;
			foundPoint = false;
			returnToVillage = true;
			if (unitMover.main.workerWeapon != null)
			{
				unitMover.main.workerWeapon.gameObject.SetActive(value: false);
			}
			if (unitMover.main.workerLog != null)
			{
				unitMover.main.workerLog.gameObject.SetActive(value: true);
			}
		}

		public virtual void stopWorker()
		{
			stop();
			if (unitMover.main.workerWeapon != null)
			{
				unitMover.main.workerWeapon.gameObject.SetActive(value: false);
			}
			if (unitMover.main.workerLog != null)
			{
				unitMover.main.workerLog.gameObject.SetActive(value: false);
			}
		}

		public virtual void update()
		{
			if (!NetworkSolutionMain.isMe(unitMover.main.playerId) || !unitMover.main.worker)
			{
				return;
			}
			if (!foundPoint && !returnToVillage && !working)
			{
				stopWorker();
				moveToTree(villageMain);
			}
			else
			{
				if (!(unitMover.navMesh != null) || !unitMover.navMesh.enabled)
				{
					return;
				}
				move(unitMover);
				unitMover.navMesh.Resume();
				unitMover.navMesh.SetDestination(moveToPoint);
				if (!unitMover.main.unit.envNeutral && !unitMover.main.worker)
				{
					unitMover.main.playerMain.updateMinimapPoint(unitMover.tr.position);
				}
				if (!returnToVillage)
				{
					working = true;
					unitMover.targets.attackTarget = targetPoint;
					unitMover.search.attackTarget(unitMover);
				}
				else
				{
					unitMover.targets.attackTarget = null;
					if (!(Misc.Vector3DistanceXZ(moveToPoint, unitMover.tr.position) > 9f))
					{
						working = false;
						unitMover.main.workerVillage.onWorkerSet(unitMover.main);
						moveToTree(unitMover.main.workerVillage);
					}
				}
				unitMover.sendPosition(moveToPoint);
			}
		}

		public virtual void stop()
		{
			unitMover.state = UnitMoverState.Idle;
			unitMover.movement.stop();
		}

		public virtual void attack()
		{
			if (unitMover.state == UnitMoverState.Moving)
			{
				unitMover.movement.stop();
			}
			unitMover.state = UnitMoverState.Attack;
			unitMover.sendPosition(unitMover.targets.attackTarget.position);
		}

		public virtual void move(UnitMover unitMover)
		{
			unitMover.state = UnitMoverState.Moving;
		}
	}

	[Serializable]
	public enum UnitMoverState
	{
		Idle,
		Moving,
		Attack,
		Manual,
		WaitForGroup
	}

	[Serializable]
	public enum UnitMoverMovementType
	{
		None,
		Rigidbody,
		NavMeshAgent,
		Transform
	}

	[Serializable]
	public enum PathfindingType
	{
		AStar,
		Native,
		AStarAndNative
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_applyPropertiesYield_00241715 : GenericGenerator<object>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<object>, IEnumerator
		{
			internal float _0024lifes_00241716;

			internal float _0024lifesMax_00241717;

			internal UnitMover _0024self__00241718;

			public _0024(float lifes, float lifesMax, UnitMover self_)
			{
				_0024lifes_00241716 = lifes;
				_0024lifesMax_00241717 = lifesMax;
				_0024self__00241718 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00241718.main.NSView.viewId.id == 0)
					{
						result = (YieldDefault(2) ? 1 : 0);
						break;
					}
					_0024self__00241718.main.NSView.RPC(_0024self__00241718.main as MonoBehaviour, new __UnitMover__applyPropertiesYield_0024callable6_00241570_76__(_0024self__00241718.main.setUnitPropertiesRPC).Method, NSTargets.OthersBuffered, _0024self__00241718.props.roadId, _0024self__00241718.props.speed, _0024self__00241718.props.sightRange, _0024self__00241718.props.attackMinRange, _0024self__00241718.props.attackRange, _0024self__00241718.props.acceleration, _0024self__00241718.props.angularSpeed, _0024self__00241718.main.currentSpeed, _0024lifes_00241716, _0024lifesMax_00241717);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal float _0024lifes_00241719;

		internal float _0024lifesMax_00241720;

		internal UnitMover _0024self__00241721;

		public _0024_applyPropertiesYield_00241715(float lifes, float lifesMax, UnitMover self_)
		{
			_0024lifes_00241719 = lifes;
			_0024lifesMax_00241720 = lifesMax;
			_0024self__00241721 = self_;
		}

		public override IEnumerator<object> GetEnumerator()
		{
			return new _0024(_0024lifes_00241719, _0024lifesMax_00241720, _0024self__00241721);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024_hide_00241722 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal float _0024time_00241723;

			internal UnitMover _0024self__00241724;

			public _0024(float time, UnitMover self_)
			{
				_0024time_00241723 = time;
				_0024self__00241724 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					if (_0024self__00241724.main == null)
					{
						_0024self__00241724.main = ((UnitMain)_0024self__00241724.GetComponent(typeof(UnitMain))) as UnitMain;
					}
					_0024self__00241724.hided = true;
					_0024self__00241724.main.hide();
					if ((bool)_0024self__00241724.navMesh)
					{
						_0024self__00241724.navMesh.enabled = false;
					}
					_0024self__00241724.collider.enabled = false;
					if (!(_0024time_00241723 <= 0f))
					{
						result = (Yield(2, new WaitForSeconds(_0024time_00241723)) ? 1 : 0);
						break;
					}
					goto IL_00d9;
				case 2:
					_0024self__00241724.show();
					goto IL_00d9;
				case 1:
					{
						result = 0;
						break;
					}
					IL_00d9:
					YieldDefault(1);
					goto case 1;
				}
				return (byte)result != 0;
			}
		}

		internal float _0024time_00241725;

		internal UnitMover _0024self__00241726;

		public _0024_hide_00241722(float time, UnitMover self_)
		{
			_0024time_00241725 = time;
			_0024self__00241726 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024time_00241725, _0024self__00241726);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024regenerate_00241727 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal float _0024delay_00241728;

			internal string _0024animationOnDie_00241729;

			internal string _0024animationOnRespawn_00241730;

			internal UnitMover _0024self__00241731;

			public _0024(float delay, string animationOnDie, string animationOnRespawn, UnitMover self_)
			{
				_0024delay_00241728 = delay;
				_0024animationOnDie_00241729 = animationOnDie;
				_0024animationOnRespawn_00241730 = animationOnRespawn;
				_0024self__00241731 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					_0024self__00241731.main.destroing = true;
					_0024self__00241731.freezed = true;
					_0024self__00241731.main.unit.health.lifes = _0024self__00241731.main.lifesMax;
					_0024self__00241731.main.updateLifes();
					_0024self__00241731.targets.attackTarget = null;
					_0024self__00241731.state = UnitMoverState.Idle;
					_0024self__00241731.main.unit.health.regenerateCount = _0024self__00241731.main.unit.health.regenerateCount - 1;
					_0024self__00241731.main.playAnimation(_0024animationOnDie_00241729, 1f);
					result = (Yield(2, new WaitForSeconds(1f)) ? 1 : 0);
					break;
				case 2:
					result = (Yield(3, new WaitForSeconds(_0024delay_00241728)) ? 1 : 0);
					break;
				case 3:
					_0024self__00241731.main.playAnimation(_0024animationOnRespawn_00241730, 1f);
					result = (Yield(4, new WaitForSeconds(1f)) ? 1 : 0);
					break;
				case 4:
					_0024self__00241731.main.markedToDestroy = false;
					_0024self__00241731.main.destroing = false;
					_0024self__00241731.freezed = false;
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal float _0024delay_00241732;

		internal string _0024animationOnDie_00241733;

		internal string _0024animationOnRespawn_00241734;

		internal UnitMover _0024self__00241735;

		public _0024regenerate_00241727(float delay, string animationOnDie, string animationOnRespawn, UnitMover self_)
		{
			_0024delay_00241732 = delay;
			_0024animationOnDie_00241733 = animationOnDie;
			_0024animationOnRespawn_00241734 = animationOnRespawn;
			_0024self__00241735 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024delay_00241732, _0024animationOnDie_00241733, _0024animationOnRespawn_00241734, _0024self__00241735);
		}
	}

	public UnitMoverMovementType movementType;

	public PathfindingType pathfindingType;

	public UnitMoverTargets targets;

	public UnitMoverProperties props;

	public UnitMoverSearch search;

	public UnitMoverMovement movement;

	public UnitMoverOrders orders;

	private UnitMoverState _state;

	public LayerMask unitLayerMask;

	public LayerMask enemyLayerMask;

	public Transform tr;

	public NavMeshAgent navMesh;

	public UnitMain main;

	private bool started;

	private bool freezed;

	private bool loaded;

	private bool hided;

	private GameObject specialIceBlock;

	private int updateCounter;

	private int updateCounterMax;

	public float manualTime;

	public int reloadSlot;

	private UnitMoverState oldState;

	private Vector3 oldTarget;

	private UnitInstance oldInstance;

	private float nextSyncTime;

	public override UnitMoverState state
	{
		get
		{
			return _state;
		}
		set
		{
			if (_state != value)
			{
				_state = value;
			}
		}
	}

	public override bool freeze
	{
		get
		{
			return freezed;
		}
		set
		{
			freezed = value;
			if (freezed)
			{
				targets.attackTarget = null;
				state = UnitMoverState.Idle;
				if (specialIceBlock == null)
				{
					BoxCollider boxCollider = ((BoxCollider)GetComponent(typeof(BoxCollider))) as BoxCollider;
					if (boxCollider != null)
					{
						Vector3 size = boxCollider.size;
						specialIceBlock = ((GameObject)UnityEngine.Object.Instantiate(ObjectCache.getCache("Prefabs/Units/Main/IceBlock") as GameObject, tr.position, tr.rotation)) as GameObject;
						specialIceBlock.transform.parent = tr;
						specialIceBlock.transform.localScale = size;
						specialIceBlock.animation.CrossFade("In");
						specialIceBlock.animation.wrapMode = WrapMode.Once;
					}
				}
			}
			else if (specialIceBlock != null)
			{
				specialIceBlock.animation.CrossFade("Out");
				specialIceBlock.animation.wrapMode = WrapMode.Once;
				UnityEngine.Object.Destroy(specialIceBlock, 1f);
			}
		}
	}

	public UnitMover()
	{
		targets = new UnitMoverTargets();
		props = new UnitMoverProperties();
		search = new UnitMoverSearch();
		movement = new UnitMoverMovement();
		orders = new UnitMoverOrders();
		updateCounterMax = 3;
		oldState = UnitMoverState.WaitForGroup;
		oldTarget = Vector3.zero;
	}

	public virtual int getStateInt(UnitMoverState val)
	{
		int result = 0;
		switch (val)
		{
		case UnitMoverState.Idle:
			result = 0;
			break;
		case UnitMoverState.Moving:
			result = 1;
			break;
		case UnitMoverState.Attack:
			result = 2;
			break;
		case UnitMoverState.Manual:
			result = 3;
			break;
		case UnitMoverState.WaitForGroup:
			result = 4;
			break;
		}
		return result;
	}

	public virtual UnitMoverState getStateEnum(int val)
	{
		UnitMoverState result = UnitMoverState.Idle;
		switch (val)
		{
		case 0:
			result = UnitMoverState.Idle;
			break;
		case 1:
			result = UnitMoverState.Moving;
			break;
		case 2:
			result = UnitMoverState.Attack;
			break;
		case 3:
			result = UnitMoverState.Manual;
			break;
		case 4:
			result = UnitMoverState.WaitForGroup;
			break;
		}
		return result;
	}

	public virtual void OnEnable()
	{
		if (specialIceBlock != null)
		{
			UnityEngine.Object.Destroy(specialIceBlock);
		}
	}

	public virtual void Awake()
	{
		tr = transform;
	}

	public virtual void playAnimationByState()
	{
		if (main.currentSpeed != 0f)
		{
			if (state == UnitMoverState.Moving || state == UnitMoverState.Manual)
			{
				main.playAnimation(props.movingAnimations, "moving", props.movingAnimationsSpeed);
			}
			if (state == UnitMoverState.Attack)
			{
				main.playAnimation(props.attackAnimations, "attack", props.attackAnimationsSpeed);
			}
			if (state == UnitMoverState.Idle)
			{
				main.playAnimation(props.idleAnimations, "idle", props.idleAnimationsSpeed);
			}
		}
	}

	public virtual void teleport(bool switcher)
	{
		Vector3 vector = search.setTeleportPoint();
		if (!(vector == Vector3.zero))
		{
			main.teleport(switcher, vector);
		}
	}

	public virtual void teleportRPC(bool switcher, Vector3 pointPosition)
	{
		started = false;
		orders.stop();
		if ((bool)navMesh)
		{
			navMesh.enabled = false;
		}
		if (!switcher)
		{
			UnitSpecial.showSpecial(UnitSpecial.teleportPrefab, tr);
		}
		tr.position = pointPosition;
		if ((bool)navMesh)
		{
			navMesh.enabled = true;
		}
		started = true;
	}

	public virtual void reset()
	{
		state = UnitMoverState.Idle;
		started = false;
		freezed = false;
		loaded = false;
		hided = false;
	}

	public virtual void init()
	{
		if (main == null)
		{
			main = ((UnitMain)GetComponent(typeof(UnitMain))) as UnitMain;
		}
		if (main.type == UnitMain.Type.Tower)
		{
			lastInit();
		}
	}

	public virtual void lastInit()
	{
		if (main.type != UnitMain.Type.Unit || NetworkSolutionMain.isMe(main.playerId))
		{
			movement.start(this);
			search.start(this);
			orders.start(this);
			targets.start(this);
			applyProperties();
			unitLayerMask = Players.getUnitLayerMask(main.playerId);
			if (main.worker)
			{
				enemyLayerMask = App.getWorkerTreeLayer(bitMask: true);
			}
			else
			{
				enemyLayerMask = Players.getEnemiesLayerMask(main.playerId);
			}
			apply();
			targets.attackTarget = null;
			orders.stopWorker();
			orders.lastStart();
		}
	}

	public virtual void applyProperties()
	{
		_applyProperties();
	}

	private void _applyProperties()
	{
		if (main == null || RuntimeServices.EqualityOperator(main.unit, null))
		{
			return;
		}
		float lifes = 0f;
		float lifesMax = 0f;
		if (main.type == UnitMain.Type.Unit)
		{
			if (RuntimeServices.EqualityOperator(main.unit.health, null))
			{
				return;
			}
			lifes = main.unit.health.lifes;
			lifesMax = main.lifesMax;
		}
		if (NetworkSolutionMain.isMe(main.playerId))
		{
			loaded = false;
			applyPropertiesRPC(main.unit.roadId, main.getSpeed(), main.getSightRange(), main.getMinAttackRange(), main.getAttackRange(), main.getAcceleration(), main.getAngularSpeed(), lifes, lifesMax);
			if (NetworkSolutionView.onlineMode)
			{
				StartCoroutine(_applyPropertiesYield(lifes, lifesMax));
			}
		}
	}

	private IEnumerator _applyPropertiesYield(float lifes, float lifesMax)
	{
		return new _0024_applyPropertiesYield_00241715(lifes, lifesMax, this).GetEnumerator();
	}

	public virtual void applyPropertiesRPC(int roadId, float speed, float sightRange, float minAttackRange, float maxAttackRange, float acceleration, float angularSpeed, float lifes, float lifesMax)
	{
		props.roadId = roadId;
		props.speed = speed;
		props.sightRange = sightRange;
		props.attackMinRange = minAttackRange;
		props.attackRange = maxAttackRange;
		props.acceleration = acceleration;
		props.angularSpeed = angularSpeed;
		if (main.type == UnitMain.Type.Unit)
		{
			main.unit.health.lifes = lifes;
			main.lifesMax = lifesMax;
			main.updateLifes();
		}
		if (movementType == UnitMoverMovementType.NavMeshAgent && navMesh != null)
		{
			navMesh.radius = props.colliderRadius;
			navMesh.height = props.colliderHeight;
			navMesh.speed = props.speed;
			navMesh.angularSpeed = props.angularSpeed;
			navMesh.acceleration = props.acceleration;
			navMesh.stoppingDistance = 1f;
		}
		loaded = true;
	}

	public virtual void hide(float time)
	{
		StartCoroutine(_hide(time));
	}

	private IEnumerator _hide(float time)
	{
		return new _0024_hide_00241722(time, this).GetEnumerator();
	}

	public virtual void show()
	{
		if (main == null)
		{
			main = ((UnitMain)GetComponent(typeof(UnitMain))) as UnitMain;
		}
		collider.enabled = true;
		if ((bool)navMesh)
		{
			navMesh.enabled = true;
		}
		main.show();
		hided = false;
	}

	public virtual void apply()
	{
		if (navMesh != null)
		{
			navMesh.enabled = true;
			if (main.type == UnitMain.Type.Unit)
			{
				state = UnitMoverState.Moving;
			}
		}
		started = true;
	}

	public virtual void reload()
	{
		if (state == UnitMoverState.Attack && (bool)targets.attackTarget)
		{
			main.reload();
		}
	}

	public virtual void hit()
	{
		if (state == UnitMoverState.Attack)
		{
			if ((bool)targets.attackTarget)
			{
				main.hit();
			}
			else
			{
				main.stopHit();
			}
		}
		else
		{
			main.stopHit();
		}
	}

	public virtual void stop()
	{
		started = false;
		if (navMesh != null)
		{
			state = UnitMoverState.Idle;
			navMesh.enabled = false;
		}
	}

	public virtual void play()
	{
		if (navMesh != null)
		{
			navMesh.enabled = true;
		}
		started = true;
	}

	public virtual IEnumerator regenerate(float delay, string animationOnDie, string animationOnRespawn)
	{
		return new _0024regenerate_00241727(delay, animationOnDie, animationOnRespawn, this).GetEnumerator();
	}

	public virtual void Update()
	{
		if (!Application.isPlaying || freeze || hided || !started || !loaded)
		{
			return;
		}
		if (NetworkSolutionMain.isMe(main.playerId))
		{
			if (state == UnitMoverState.WaitForGroup)
			{
				return;
			}
			if (main.type == UnitMain.Type.Tower)
			{
				state = UnitMoverState.Attack;
			}
			orders.update();
			if (state != UnitMoverState.Manual && !main.worker && main.canAttack)
			{
				updateCounter++;
				if (updateCounter > updateCounterMax)
				{
					updateCounter = 0;
					if (main.type == UnitMain.Type.Unit && !main.worker && movementType != UnitMoverMovementType.None)
					{
						search.moveTarget(this);
					}
					search.attackTarget(this);
				}
			}
			movement.update();
			playAnimationByState();
			return;
		}
		if (main.type == UnitMain.Type.Tower)
		{
			state = UnitMoverState.Attack;
		}
		if (state != UnitMoverState.Attack && (main.netUnitTarget != Vector3.zero || main.netUnitTargetInstance != null))
		{
			navMesh.Resume();
			if (main.netUnitTargetInstance != null)
			{
				navMesh.SetDestination(main.netUnitTargetInstance.transform.position);
			}
			else
			{
				navMesh.SetDestination(main.netUnitTarget);
			}
		}
	}

	public virtual void sendPosition(Vector3 target)
	{
		if (movementType != UnitMoverMovementType.None && NetworkSolutionView.onlineMode && NetworkSolutionMain.isMe(main.playerId) && !(target == Vector3.zero) && ((oldTarget != target && oldInstance == null) || targets.unitInstance != oldInstance || oldState != state))
		{
			NetworkSolutionViewID networkSolutionViewID = null;
			if (targets.unitInstance != null && targets.unitInstance.isUnit())
			{
				networkSolutionViewID = targets.unitInstance.getPlayerIdUnitMain.NSView.viewId;
			}
			int stateInt = getStateInt(state);
			main.NSView.RPC(main as MonoBehaviour, new __UnitMover_sendPosition_0024callable7_00241916_116__(main.syncUnitPositionRPC).Method, NSTargets.OthersBuffered, tr.position, tr.rotation, target, stateInt, networkSolutionViewID);
			oldTarget = target;
			oldState = state;
			oldInstance = targets.unitInstance;
			nextSyncTime = Time.time + 0.5f;
		}
	}
}
