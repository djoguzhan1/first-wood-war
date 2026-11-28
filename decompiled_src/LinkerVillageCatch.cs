using System;
using UnityEngine;

[Serializable]
[ExecuteInEditMode]
public class LinkerVillageCatch : MonoBehaviourExt
{
	public ParticleAnimator flashSmooth;

	public ParticleAnimator halfcirclesOnGround;

	public ParticleAnimator lightbeams;

	public ParticleAnimator linesUpwards;

	public ParticleAnimator linesWide;

	public ParticleAnimator runesOnGround;

	public bool rotate;

	public float rotationSpeed;

	public float rotationSide;

	public Transform rotationTr;

	public ParticleSystem rotationParticle;

	public int playerId;

	public LinkerVillageCatchColors[] players;

	private float rotTimer;

	public LinkerVillageCatch()
	{
		rotationSpeed = 3f;
		rotationSide = 1f;
		players = new LinkerVillageCatchColors[5];
	}

	public virtual void OnEnable()
	{
		if (playerId != 0)
		{
			if ((bool)flashSmooth)
			{
				players[playerId - 1].colors1 = flashSmooth.colorAnimation;
			}
			if ((bool)halfcirclesOnGround)
			{
				players[playerId - 1].colors2 = halfcirclesOnGround.colorAnimation;
			}
			if ((bool)lightbeams)
			{
				players[playerId - 1].colors3 = lightbeams.colorAnimation;
			}
			if ((bool)linesUpwards)
			{
				players[playerId - 1].colors4 = linesUpwards.colorAnimation;
			}
			if ((bool)linesWide)
			{
				players[playerId - 1].colors5 = linesWide.colorAnimation;
			}
			if ((bool)runesOnGround)
			{
				players[playerId - 1].colors6 = runesOnGround.colorAnimation;
			}
		}
	}

	public virtual void setColor(int playerId)
	{
		if (playerId != 0)
		{
			if ((bool)flashSmooth)
			{
				flashSmooth.colorAnimation = players[playerId - 1].colors1;
			}
			if ((bool)halfcirclesOnGround)
			{
				halfcirclesOnGround.colorAnimation = players[playerId - 1].colors2;
			}
			if ((bool)lightbeams)
			{
				lightbeams.colorAnimation = players[playerId - 1].colors3;
			}
			if ((bool)linesUpwards)
			{
				linesUpwards.colorAnimation = players[playerId - 1].colors4;
			}
			if ((bool)linesWide)
			{
				linesWide.colorAnimation = players[playerId - 1].colors5;
			}
			if ((bool)runesOnGround)
			{
				runesOnGround.colorAnimation = players[playerId - 1].colors6;
			}
			if ((bool)rotationParticle)
			{
				rotationParticle.startColor = players[playerId - 1].colors4[0];
			}
		}
	}

	public virtual void setSize(float size)
	{
		if ((bool)halfcirclesOnGround)
		{
			halfcirclesOnGround.particleEmitter.minSize = size * 3f + size / 2f - 10f;
			halfcirclesOnGround.particleEmitter.maxSize = size * 3f + size / 2f;
		}
		if ((bool)rotationParticle)
		{
			Vector3 localPosition = rotationParticle.transform.localPosition;
			float num = (localPosition.x = size);
			Vector3 vector = (rotationParticle.transform.localPosition = localPosition);
		}
	}

	public virtual void Update()
	{
		if (rotate && (bool)rotationTr)
		{
			rotTimer += rotationSide * Time.deltaTime / rotationSpeed;
			float y = Mathf.Lerp(0f, 360f, rotTimer);
			Quaternion localRotation = rotationTr.localRotation;
			Vector3 eulerAngles = localRotation.eulerAngles;
			float num = (eulerAngles.y = y);
			Vector3 vector = (localRotation.eulerAngles = eulerAngles);
			Quaternion quaternion = (rotationTr.localRotation = localRotation);
			rotationParticle.Emit(1);
			if (!(rotTimer <= 1f))
			{
				rotTimer = 0f;
			}
			if (!(rotTimer >= 0f))
			{
				rotTimer = 1f;
			}
		}
	}

	public virtual void Main()
	{
	}
}
