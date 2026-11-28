using System;
using UnityEngine;

[Serializable]
public class PathCamera : IgnoreTime
{
	private Transform[] path;

	private Vector3[] pathVector;

	public Transform[] pathZoom;

	private Vector3[] pathVectorZoom;

	public Transform[] pathMain;

	private Vector3[] pathVectorMain;

	private bool setMain;

	private bool setZoom;

	private Vector3 line1Pos;

	private Vector3 line2Pos;

	private Vector3 curLinePos;

	private float notImmTimer;

	private Transform notImmTr;

	private Vector3 notImmStartPosition;

	private Vector3 notImmEndPosition;

	private Quaternion notImmStartRotation;

	private Quaternion notImmEndRotation;

	private bool notImmStarted;

	private bool notImmZoom;

	private bool inited;

	[NonSerialized]
	public static PathCamera instance;

	private Vector3 offsetSide;

	private bool initedOffsetSide;

	private Vector3 curPath1;

	private Vector3 curPath2;

	private float calculatedNormalize;

	private float lastNormalize;

	public PathCamera()
	{
		offsetSide = Vector3.zero;
		calculatedNormalize = -1f;
	}

	private void init()
	{
		if (!inited)
		{
			inited = true;
			instance = this;
			pathVectorMain = new Vector3[pathMain.Length];
			pathVectorZoom = new Vector3[pathZoom.Length];
			int num = 0;
			for (num = 0; num < pathMain.Length; num++)
			{
				ref Vector3 reference = ref pathVectorMain[num];
				reference = pathMain[num].position;
			}
			for (num = 0; num < pathZoom.Length; num++)
			{
				ref Vector3 reference2 = ref pathVectorZoom[num];
				reference2 = pathZoom[num].position;
			}
		}
	}

	public static bool isZoom()
	{
		return (!instance.setMain && instance.setZoom) ? true : false;
	}

	public virtual bool isZooming()
	{
		return notImmZoom;
	}

	public virtual void Update()
	{
		if (!App.isGameEnds() && notImmStarted)
		{
			notImmTimer = realTimeDelta / 0.5f;
			notImmTr.position = Vector3.Lerp(notImmStartPosition, notImmEndPosition, notImmTimer);
			notImmTr.rotation = Quaternion.Lerp(notImmStartRotation, notImmEndRotation, notImmTimer);
			GlobalEventsExt.OnCameraRotationEvent();
			if (!(notImmTimer < 1f))
			{
				notImmStarted = false;
				notImmZoom = false;
				notImmTr.position = notImmEndPosition;
				notImmTr.rotation = notImmEndRotation;
			}
		}
	}

	public virtual void onDragBegin()
	{
		if (!notImmZoom)
		{
			notImmStarted = false;
			initedOffsetSide = false;
		}
	}

	public virtual Vector3 getStartPoint()
	{
		init();
		return pathVectorMain[0];
	}

	public virtual Vector3 getEndPoint()
	{
		init();
		return pathVectorMain[1];
	}

	public virtual bool setMainPath()
	{
		init();
		path = pathMain;
		pathVector = pathVectorMain;
		bool result = false;
		if (setZoom)
		{
			result = true;
			notImmZoom = true;
		}
		offsetSide.z = 0f;
		setZoom = false;
		setMain = true;
		return result;
	}

	public virtual bool setZoomPath()
	{
		init();
		path = pathZoom;
		pathVector = pathVectorZoom;
		bool result = false;
		if (setMain)
		{
			result = true;
			notImmZoom = true;
		}
		offsetSide.z = 0f;
		setZoom = true;
		setMain = false;
		return result;
	}

	private void checkPathType()
	{
		if (!setZoom && !setMain)
		{
			setMainPath();
		}
	}

	private Vector3 correctOffset(Vector3 offset)
	{
		if (!initedOffsetSide)
		{
			initedOffsetSide = true;
			offsetSide = Vector3.one;
			if (!(Mathf.Abs(offset.x) < Mathf.Abs(offset.z)))
			{
				offsetSide.z = 0f;
			}
			if (!(Mathf.Abs(offset.z) <= Mathf.Abs(offset.x)))
			{
				offsetSide.x = 0f;
			}
		}
		offset = Misc.vectorsMultiply(offset, offsetSide);
		return offset;
	}

	public virtual void correctPosition(Transform tr, Vector3 offset)
	{
		checkPathType();
		offset = correctOffset(offset);
		Vector3 position = tr.position;
		position.x += offset.x;
		position.z += offset.z;
		setPosition(tr, position);
	}

	public virtual void setPosition(Transform tr, Vector3 position)
	{
		checkPathType();
		setPosition(tr, position, imm: true);
	}

	public virtual void setPosition(Transform tr, Vector3 position, bool imm)
	{
		if (!App.isGameEnds())
		{
			if (imm)
			{
				notImmStarted = false;
				tr.rotation = calcRotationSetPositionY(tr, position);
				GlobalEventsExt.OnCameraRotationEvent();
				return;
			}
			notImmTr = tr;
			notImmStartPosition = tr.position;
			notImmStartRotation = tr.rotation;
			notImmEndRotation = calcRotationSetPositionY(null, position);
			resetRealTimeDelta();
			notImmTimer = 0f;
			notImmStarted = true;
		}
	}

	private Quaternion calcRotationSetPositionY(Transform tr, Vector3 pos)
	{
		Quaternion quaternion = default(Quaternion);
		if (offsetSide.z == 0f || line1Pos == Vector3.zero)
		{
			line1Pos = closestPointOnLine(path[0].position, path[1].position, pos);
		}
		curPath1 = Vector3.Lerp(path[1].position, path[2].position, calculatedNormalize);
		curPath2 = Vector3.Lerp(path[0].position, path[3].position, calculatedNormalize);
		curLinePos = closestPointOnLine(curPath2, curPath1, pos);
		float num = calcNormalize(curPath2, curPath1, curLinePos);
		line2Pos = Vector3.Lerp(path[3].position, path[2].position, num);
		Quaternion quaternion2 = findRotation(path[0], path[1], line1Pos, num);
		Quaternion to = findRotation(path[3], path[2], line2Pos, num);
		if (offsetSide.x == 0f || calculatedNormalize == -1f)
		{
			calculatedNormalize = calcNormalize(line1Pos, line2Pos, pos);
			if (!(pos.z > line1Pos.z))
			{
				calculatedNormalize = 0f;
			}
			if (!(pos.z < line2Pos.z))
			{
				calculatedNormalize = 1f;
			}
		}
		quaternion = Quaternion.Lerp(quaternion2, to, calculatedNormalize);
		Vector3 position = Vector3.Lerp(line1Pos, line2Pos, calculatedNormalize);
		if (tr == null)
		{
			notImmEndPosition = position;
		}
		else
		{
			tr.position = position;
		}
		return quaternion;
	}

	private Quaternion findRotation(Transform p1, Transform p2, Vector3 tr, float norm)
	{
		float num = norm;
		if (norm == -1f)
		{
			num = calcNormalize(p1, p2, tr);
		}
		lastNormalize = num;
		return Quaternion.Lerp(p1.localRotation, p2.transform.localRotation, lastNormalize);
	}

	private float calcNormalize(Transform p1, Transform p2, Vector3 tr)
	{
		return calcNormalize(p1.position, p2.position, tr);
	}

	private float calcNormalize(Vector3 p1, Vector3 p2, Vector3 tr)
	{
		float num = Vector3.Distance(tr, p1) * 100f / Vector3.Distance(p1, p2);
		return num / 100f;
	}

	private Vector3 closestPointOnLine(Vector3 vA, Vector3 vB, Vector3 vPoint)
	{
		Vector3 rhs = vPoint - vA;
		Vector3 normalized = (vB - vA).normalized;
		float num = Vector3.Distance(vA, vB);
		float num2 = Vector3.Dot(normalized, rhs);
		Vector3 result;
		if (!(num2 > 0f))
		{
			result = vA;
		}
		else if (!(num2 < num))
		{
			result = vB;
		}
		else
		{
			Vector3 vector = normalized * num2;
			Vector3 vector2 = vA + vector;
			result = vector2;
		}
		return result;
	}
}
