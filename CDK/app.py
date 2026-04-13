#!/usr/bin/env python3
import os
import aws_cdk as cdk
from cdk.cdk_stack import Dynamodbstack


app = cdk.App()

Dynamodbstack(app, "Dynamodbstack",)

app.synth()
