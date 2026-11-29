using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using Boo.Lang.Runtime;
using UnityEngine;

[Serializable]
public class SpecialEffect : MonoBehaviourExt
{
	[Serializable]
	public enum Type
	{
		Destroy,
		Create,
		Mining
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024DoEffect_00241356 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal Collider[] _0024cols_00241357;

			internal Collider _0024col_00241358;

			internal UnitMain _0024uMain_00241359;

			internal Transform[] _0024points_00241360;

			internal Vector3 _0024randomOffset_00241361;

			internal int _0024i_00241362;

			internal Transform _0024point_00241363;

			internal NavMeshHit _0024_0024169_00241364;

			internal NavMeshHit _0024navMeshHit_00241365;

			internal int _0024_0024272_00241366;

			internal Collider[] _0024_0024273_00241367;

			internal int _0024_0024274_00241368;

			internal int _0024playerId_00241369;

			internal SpecialEffect _0024self__00241370;

			public _0024(int playerId, SpecialEffect self_)
			{
				_0024playerId_00241369 = playerId;
				_0024self__00241370 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (Yield(2, new WaitForSeconds(_0024self__00241370.playTime)) ? 1 : 0);
					break;
				case 2:
					if (_0024self__00241370.type == Type.Destroy)
					{
						_0024cols_00241357 = Physics.OverlapSphere(_0024self__00241370.transform.position, _0024self__00241370.radius, Players.getEnemiesLayerMask(_0024playerId_00241369));
						_0024_0024272_00241366 = 0;
						_0024_0024273_00241367 = _0024cols_00241357;
						for (_0024_0024274_00241368 = _0024_0024273_00241367.Length; _0024_0024272_00241366 < _0024_0024274_00241368; _0024_0024272_00241366++)
						{
							_0024uMain_00241359 = ((UnitMain)_0024_0024273_00241367[_0024_0024272_00241366].GetComponent(typeof(UnitMain))) as UnitMain;
							if (_0024uMain_00241359 != null && !_0024uMain_00241359.unit.special.specialEffectBlock)
							{
								_0024uMain_00241359.destroy();
							}
							_0024uMain_00241359 = null;
						}
						_0024cols_00241357 = null;
					}
					if (_0024self__00241370.type == Type.Mining && _0024self__00241370.buildingMain != null && !RuntimeServices.EqualityOperator(_0024self__00241370.resources, null) && NetworkSolutionMain.isMe(_0024playerId_00241369))
					{
						_0024self__00241370.buildingMain.playerMain.resources.mining(_0024self__00241370.resources);
					}
					if (_0024self__00241370.type == Type.Create && _0024self__00241370.buildingMain != null && NetworkSolutionMain.isMe(_0024playerId_00241369))
					{
						_0024points_00241360 = PathPoints.getPointsInRadius(_0024self__00241370.transform.position, _0024self__00241370.radius);
						_0024randomOffset_00241361 = default(Vector3);
						if (!RuntimeServices.EqualityOperator(_0024points_00241360, null) && _0024points_00241360.Length > 0)
						{
							for (_0024i_00241362 = 0; _0024i_00241362 < _0024self__00241370.createUnitsCount; _0024i_00241362++)
							{
								_0024point_00241363 = _0024points_00241360[UnityEngine.Random.Range(0, _0024points_00241360.Length)];
								_0024randomOffset_00241361 = new Vector3(0f + UnityEngine.Random.Range(-3f, 3f), 0f, 0f + UnityEngine.Random.Range(-3f, 3f));
								_0024_0024169_00241364 = default(NavMeshHit);
								_0024navMeshHit_00241365 = _0024_0024169_00241364;
								if (NavMesh.SamplePosition(_0024point_00241363.transform.position + _0024randomOffset_00241361, out _0024navMeshHit_00241365, 10f, -1))
								{
									_0024randomOffset_00241361 = _0024navMeshHit_00241365.position - _0024point_00241363.transform.position;
								}
								else
								{
									_0024randomOffset_00241361 = Vector3.zero;
								}
								_0024self__00241370.StartCoroutine_Auto(_0024self__00241370.generateUnit(_0024point_00241363.transform.position + _0024randomOffset_00241361, UnityEngine.Random.Range(0f, 5f)));
							}
						}
					}
					result = (Yield(3, new WaitForSeconds(_0024self__00241370.destroyTime)) ? 1 : 0);
					break;
				case 3:
					UnityEngine.Object.Destroy(_0024self__00241370.gameObject);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal int _0024playerId_00241371;

		internal SpecialEffect _0024self__00241372;

		public _0024DoEffect_00241356(int playerId, SpecialEffect self_)
		{
			_0024playerId_00241371 = playerId;
			_0024self__00241372 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024playerId_00241371, _0024self__00241372);
		}
	}

	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024generateUnit_00241373 : GenericGenerator<WaitForSeconds>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<WaitForSeconds>, IEnumerator
		{
			internal GameObject _0024go_00241374;

			internal Vector3 _0024position_00241375;

			internal float _0024delay_00241376;

			internal SpecialEffect _0024self__00241377;

			public _0024(Vector3 position, float delay, SpecialEffect self_)
			{
				_0024position_00241375 = position;
				_0024delay_00241376 = delay;
				_0024self__00241377 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (Yield(2, new WaitForSeconds(_0024delay_00241376)) ? 1 : 0);
					break;
				case 2:
					_0024go_00241374 = ((GameObject)UnityEngine.Object.Instantiate(_0024self__00241377.particleInstance, _0024position_00241375, Quaternion.identity)) as GameObject;
					_0024go_00241374.particleSystem.Play();
					UnityEngine.Object.Destroy(_0024go_00241374, _0024self__00241377.destroyTime);
					_0024go_00241374 = null;
					_0024self__00241377.buildingMain.unitCast(_0024position_00241375, _0024self__00241377.createUnit);
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal Vector3 _0024position_00241378;

		internal float _0024delay_00241379;

		internal SpecialEffect _0024self__00241380;

		public _0024generateUnit_00241373(Vector3 position, float delay, SpecialEffect self_)
		{
			_0024position_00241378 = position;
			_0024delay_00241379 = delay;
			_0024self__00241380 = self_;
		}

		public override IEnumerator<WaitForSeconds> GetEnumerator()
		{
			return new _0024(_0024position_00241378, _0024delay_00241379, _0024self__00241380);
		}
	}

	public ParticleSystem particle;

	public GameObject particleInstance;

	public float deltaY;

	public Type type;

	public float radius;

	public float playTime;

	public float destroyTime;

	public PlayerResources resources;

	public bool createUnitFromPlayer;

	public int createUnitsCount;

	public StorageUnit createUnit;

	public bool createEnemyUnit;

	private BuildingMain buildingMain;

	public SpecialEffect()
	{
		type = Type.Destroy;
	}

	public virtual void Play(BuildingMain buildingMain, Vector3 position, int index, int playerId)
	{
		transform.position = position;
		float y = transform.position.y + deltaY;
		Vector3 position2 = transform.position;
		float num = (position2.y = y);
		Vector3 vector = (transform.position = position2);
		if (createEnemyUnit)
		{
			playerId = ((!createEnemyUnit) ? playerId : Players.getOtherPlayerId(playerId));
			this.buildingMain = Players.getBuildingMain(playerId);
		}
		else
		{
			this.buildingMain = buildingMain;
		}
		if (createUnitFromPlayer)
		{
			createUnit = this.buildingMain.buildingUnits[0].unitData.branchLevel;
		}
		if (particle != null)
		{
			particle.Play();
		}
		StartCoroutine(DoEffect(playerId));
	}

	private IEnumerator DoEffect(int playerId)
	{
		return new _0024DoEffect_00241356(playerId, this).GetEnumerator();
	}

	private IEnumerator generateUnit(Vector3 position, float delay)
	{
		return new _0024generateUnit_00241373(position, delay, this).GetEnumerator();
	}
}
