using System;
using System.Collections;
using System.Collections.Generic;
using System.Runtime.CompilerServices;
using Boo.Lang;
using CompilerGenerated;
using UnityEngine;

[Serializable]
public class CameraMovement : IgnoreTime
{
	[Serializable]
	[CompilerGenerated]
	internal sealed class _0024jiggleCamWait_00242181 : GenericGenerator<Coroutine>
	{
		[Serializable]
		[CompilerGenerated]
		internal sealed class _0024 : GenericGeneratorEnumerator<Coroutine>, IEnumerator
		{
			internal float _0024duration_00242182;

			internal float _0024amt_00242183;

			internal CameraMovement _0024self__00242184;

			public _0024(float duration, float amt, CameraMovement self_)
			{
				_0024duration_00242182 = duration;
				_0024amt_00242183 = amt;
				_0024self__00242184 = self_;
			}

			public override bool MoveNext()
			{
				int result;
				switch (_state)
				{
				default:
					result = (Yield(2, _0024self__00242184.StartCoroutine_Auto(_0024self__00242184.WaitForSecondsIgnore(_0024duration_00242182))) ? 1 : 0);
					break;
				case 2:
					_0024self__00242184.cameraShake.localPosition = Vector3.zero;
					_0024self__00242184.jiggleAmt -= _0024amt_00242183;
					if (!(_0024self__00242184.jiggleAmt > 0f))
					{
						_0024self__00242184.jiggleAmt = 0f;
						_0024self__00242184.jiggle = false;
					}
					YieldDefault(1);
					goto case 1;
				case 1:
					result = 0;
					break;
				}
				return (byte)result != 0;
			}
		}

		internal float _0024duration_00242185;

		internal float _0024amt_00242186;

		internal CameraMovement _0024self__00242187;

		public _0024jiggleCamWait_00242181(float duration, float amt, CameraMovement self_)
		{
			_0024duration_00242185 = duration;
			_0024amt_00242186 = amt;
			_0024self__00242187 = self_;
		}

		public override IEnumerator<Coroutine> GetEnumerator()
		{
			return new _0024(_0024duration_00242185, _0024amt_00242186, _0024self__00242187);
		}
	}

	public bool controlActive;

	public Transform cameraShake;

	public PathCamera cameraPath;

	public bool initAuto;

	private bool videoViewInProgress;

	public bool endedView;

	public GameObject bottomCamera;

	public GameObject topCamera;

	private bool jiggle;

	private float jiggleAmt;

	private float pitchDistanceStart;

	private Vector3 startPositionVector;

	public CameraMovement()
	{
		controlActive = true;
		startPositionVector = Vector3.zero;
	}

	public virtual void inactiveCameras()
	{
		bottomCamera.SetActive(value: false);
		topCamera.SetActive(value: false);
	}

	public virtual void activeCameras()
	{
		bottomCamera.SetActive(value: true);
		topCamera.SetActive(value: true);
	}

	public virtual void OnEnable()
	{
		GlobalEventsExt.OnLateLoad += OnLateLoad;
		GlobalEventsExt.OnLoadBegin += OnLoadBegin;
		FingerGestures.OnFingerUp += OnFingerUp;
		FingerGestures.OnDragBegin += OnDragBegin;
		FingerGestures.OnDragMove += OnDragMove;
		FingerGestures.OnDragEnd += OnDragEnd;
		FingerGestures.OnPinchBegin += OnPinchBegin;
		FingerGestures.OnPinchEnd += OnPinchEnd;
	}

	public virtual void OnDisable()
	{
		GlobalEventsExt.OnLateLoad -= OnLateLoad;
		GlobalEventsExt.OnLoadBegin -= OnLoadBegin;
		FingerGestures.OnFingerUp -= OnFingerUp;
		FingerGestures.OnDragBegin -= OnDragBegin;
		FingerGestures.OnDragMove -= OnDragMove;
		FingerGestures.OnDragEnd -= OnDragEnd;
		FingerGestures.OnPinchBegin -= OnPinchBegin;
		FingerGestures.OnPinchEnd -= OnPinchEnd;
	}

	public virtual void Awake()
	{
		if (initAuto && App.mainCamera == null)
		{
			App.initialize();
		}
		GameObject gameObject = GameObject.FindGameObjectWithTag("CameraPathContainer");
		if (gameObject != null)
		{
			cameraPath = ((PathCamera)gameObject.GetComponent(typeof(PathCamera))) as PathCamera;
		}
	}

	public virtual void Update()
	{
		if (jiggle)
		{
			Vector3 vector = new Vector3(UnityEngine.Random.value * jiggleAmt * 2f - jiggleAmt, UnityEngine.Random.value * jiggleAmt * 2f - jiggleAmt, UnityEngine.Random.value * jiggleAmt * 2f - jiggleAmt);
			cameraShake.localPosition += vector;
		}
	}

	public virtual void shakeCamera(float amt, float duration)
	{
		jiggleAmt += amt;
		jiggle = true;
		StartCoroutine(jiggleCamWait(duration, amt));
	}

	public virtual IEnumerator jiggleCamWait(float duration, float amt)
	{
		return new _0024jiggleCamWait_00242181(duration, amt, this).GetEnumerator();
	}

	public virtual void OnPinchBegin(Vector2 fingerPos1, Vector2 fingerPos2)
	{
		if (controlActive)
		{
			pitchDistanceStart = Vector3.Distance(fingerPos1, fingerPos2);
		}
	}

	public virtual void OnPinchMove(Vector2 fingerPos1, Vector2 fingerPos2, float delta)
	{
		if (controlActive)
		{
			if (!(delta <= 0f) && cameraPath.setZoomPath())
			{
				cameraPath.setPosition(transform, transform.position, imm: false);
			}
			if (!(delta >= 0f) && cameraPath.setMainPath())
			{
				cameraPath.setPosition(transform, transform.position, imm: false);
			}
		}
	}

	public virtual void OnPinchEnd(Vector2 fingerPos1, Vector2 fingerPos2)
	{
		if (controlActive)
		{
			float num = Vector3.Distance(fingerPos1, fingerPos2);
			if (!(num + 20f > pitchDistanceStart))
			{
				OnPinchMove(fingerPos1, fingerPos2, num - pitchDistanceStart);
			}
			if (!(num - 20f < pitchDistanceStart))
			{
				OnPinchMove(fingerPos1, fingerPos2, num - pitchDistanceStart);
			}
		}
	}

	public virtual void OnFingerUp(int fingerId, Vector2 fingerPos, float delta)
	{
		if (videoViewInProgress)
		{
			PreviewCamera.instance.stop();
		}
	}

	public virtual void OnLateLoad()
	{
		cameraPath.setPosition(transform, cameraPath.getStartPoint());
	}

	public virtual void OnLoadBegin()
	{
		if (!NetworkSolutionView.onlineMode)
		{
			if (!(Tutorial.instance != null))
			{
				videoView();
			}
			return;
		}
		if (NetworkSolution.isServer())
		{
			cameraPath.setPosition(transform, cameraPath.getEndPoint());
		}
		else
		{
			cameraPath.setPosition(transform, cameraPath.getStartPoint());
		}
		activeCameras();
		App.playGame(inMultiplayer: true);
		App.normalView();
		endedView = true;
		videoViewInProgress = false;
	}

	public virtual void endVideoView()
	{
		cameraPath.setPosition(transform, cameraPath.getEndPoint());
		activeCameras();
		endedView = true;
		videoViewInProgress = false;
		App.playGame(inMultiplayer: false);
		App.normalView();
	}

	private void onEndVideoView()
	{
		endVideoView();
	}

	private void videoView()
	{
		inactiveCameras();
		videoViewInProgress = true;
		endedView = false;
		if (PreviewCamera.instance != null)
		{
			App.fullVideoView();
			App.pauseGame(cameraStop: true, inMultiplayer: false);
			PreviewCamera.instance.play(transform, new FwwBooCallable(new __VillageMain_upgradeVillage_0024callable8_0024755_69__(onEndVideoView)));
		}
		else
		{
			onEndVideoView();
		}
	}

	public virtual void OnDragBegin(Vector2 fingerPos, Vector2 startPos)
	{
		if (Tutorial.instance != null || !controlActive)
		{
			return;
		}
		if (!App.mainCamera)
		{
			App.mainCamera = Camera.main;
		}
		if (cameraPath.isZooming())
		{
			return;
		}
		startPositionVector = Vector3.zero;
		if (PlayerPrefsExt.GetInt("Application.prefs.cameraMovement", 0) == 0)
		{
			Ray ray = App.mainCamera.ScreenPointToRay(startPos);
			RaycastHit hitInfo = default(RaycastHit);
			if (Physics.Raycast(ray, out hitInfo, 1000f, App.getTerrainLayer(bitMask: true)))
			{
				startPositionVector = hitInfo.point;
			}
		}
		else
		{
			startPositionVector = new Vector3(startPos.x, 0f, startPos.y);
		}
		cameraPath.onDragBegin();
	}

	public virtual void OnDragEnd(Vector2 fingerPos)
	{
		if (!(Tutorial.instance != null) && controlActive && !cameraPath.isZooming())
		{
			startPositionVector = Vector3.zero;
		}
	}

	public virtual void OnDragMove(Vector2 fingerPos, Vector2 delta)
	{
		if (Tutorial.instance != null || !controlActive || startPositionVector == Vector3.zero)
		{
			return;
		}
		if (!App.mainCamera)
		{
			App.mainCamera = Camera.main;
		}
		if (cameraPath.isZooming())
		{
			return;
		}
		Vector3 vector;
		if (PlayerPrefsExt.GetInt("Application.prefs.cameraMovement", 0) == 0)
		{
			Ray ray = App.mainCamera.ScreenPointToRay(fingerPos);
			RaycastHit hitInfo = default(RaycastHit);
			vector = Vector3.zero;
			if (Physics.Raycast(ray, out hitInfo, 1000f, App.getTerrainLayer(bitMask: true)))
			{
				vector = startPositionVector - hitInfo.point;
			}
		}
		else
		{
			vector = new Vector3(delta.x, 0f, delta.y) / 5f;
			vector = -vector;
		}
		if (!(vector == Vector3.zero))
		{
			cameraPath.correctPosition(transform, vector);
		}
	}
}
